-- PostgreSQL schema: relational operational truth and slot integrity.
CREATE TABLE IF NOT EXISTS customers (customer_id TEXT PRIMARY KEY, full_name TEXT NOT NULL, phone TEXT NOT NULL, do_not_call BOOLEAN NOT NULL DEFAULT FALSE);
CREATE TABLE IF NOT EXISTS technicians (technician_id TEXT PRIMARY KEY, full_name TEXT NOT NULL, skill TEXT);
CREATE TABLE IF NOT EXISTS visits (visit_id TEXT PRIMARY KEY, customer_id TEXT REFERENCES customers(customer_id), technician_id TEXT REFERENCES technicians(technician_id), visit_date DATE NOT NULL, time_slot TEXT NOT NULL, status TEXT NOT NULL, appliance TEXT, issue TEXT, landmark TEXT, CONSTRAINT uq_technician_slot UNIQUE (technician_id, visit_date, time_slot));
CREATE TABLE IF NOT EXISTS waiting_list (waiting_id TEXT PRIMARY KEY, customer_id TEXT REFERENCES customers(customer_id), priority INTEGER NOT NULL, requested_date DATE);
CREATE TABLE IF NOT EXISTS call_responses (call_id TEXT PRIMARY KEY, customer_id TEXT REFERENCES customers(customer_id), raw_response TEXT, call_status TEXT, intent TEXT, created_at TIMESTAMPTZ DEFAULT NOW());
CREATE TABLE IF NOT EXISTS final_schedule (schedule_id TEXT PRIMARY KEY, visit_id TEXT REFERENCES visits(visit_id), technician_id TEXT REFERENCES technicians(technician_id), visit_date DATE NOT NULL, time_slot TEXT NOT NULL, customer_id TEXT REFERENCES customers(customer_id), reason TEXT, CONSTRAINT uq_schedule_slot UNIQUE (technician_id, visit_date, time_slot));
-- Tomorrow's schedule by technician:
SELECT t.technician_id, t.full_name, v.visit_date, v.time_slot, c.full_name AS customer, v.status FROM visits v JOIN technicians t USING (technician_id) JOIN customers c USING (customer_id) WHERE v.visit_date = CURRENT_DATE + INTERVAL '1 day' ORDER BY t.technician_id, v.time_slot;
-- Agent decision audit table (MongoDB remains the preferred transcript store).
CREATE TABLE IF NOT EXISTS agent_decisions (
    decision_id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL REFERENCES customers(customer_id),
    decision TEXT NOT NULL,
    reason TEXT NOT NULL,
    human_handoff BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
