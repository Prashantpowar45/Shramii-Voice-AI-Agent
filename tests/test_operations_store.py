import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.pool import StaticPool
from app.services import operations_store as store


@pytest.fixture
def isolated_store(monkeypatch):
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    store.md.create_all(test_engine)
    monkeypatch.setattr(store, "engine", test_engine)
    yield test_engine
    test_engine.dispose()


def _request(customer_id, issue="Washing machine making noise near City Mall morning"):
    saved = store.save_interaction(
        customer_id, "1", "answered", "confirm",
        {"appliance": "washing machine", "problem_description": issue,
         "address_landmark": "City Mall", "preferred_time_slot": "morning",
         "urgent": False},
        "visit_confirmed_pending_details", "confirmed", False,
    )
    return saved["request_id"]


def test_cancel_without_active_appointment_is_explicit(isolated_store):
    customer_id = store.create_customer("C1", "Test Customer", "+91 98765 43210")
    result = store.cancel_latest_appointment(customer_id)
    assert result == {"status": "no_active_appointment"}


def test_cancel_releases_slot_and_promotes_oldest_waitlist(isolated_store):
    first = store.create_customer("C1", "First Customer", "1111111111")
    second = store.create_customer("C2", "Second Customer", "2222222222")
    first_request = _request(first)
    second_request = _request(second)
    booking = store.reserve_slot(first_request, first, "2030-01-10", "morning")
    assert booking["status"] == "confirmed"

    # Occupy every slot to put the second request on the waitlist.
    for i in range(11):
        customer = store.create_customer(f"C{i+3}", f"Customer {i+3}", f"99999999{i:02d}")
        request_id = _request(customer)
        store.reserve_slot(request_id, customer, "2030-01-10")

    waiting = store.reserve_slot(second_request, second, "2030-01-10")
    assert waiting["status"] == "waitlisted"

    cancelled = store.cancel_latest_appointment(first)
    assert cancelled["status"] == "cancelled"
    assert cancelled["waitlist_promoted"] == second

    with isolated_store.connect() as connection:
        promoted = connection.execute(
            select(store.appointments).where(
                store.appointments.c.customer_id == second,
                store.appointments.c.status == "confirmed",
            )
        ).mappings().first()
        wait_row = connection.execute(
            select(store.waitlist).where(store.waitlist.c.customer_id == second)
        ).mappings().first()
    assert promoted is not None
    assert promoted["time_slot"] == booking["time_slot"]
    assert wait_row["status"] == "scheduled"


def test_phone_normalization_reuses_same_customer(isolated_store):
    first = store.create_customer("C1", "Test Customer", "+91 98765 43210")
    second = store.create_customer("C2", "Updated Name", " +91-98765-43210 ")
    assert first == second
