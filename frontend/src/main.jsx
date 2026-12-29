import React, { useState } from 'react';
import { createRoot } from 'react-dom/client';
import { Activity, ArrowUpRight, Bot, CheckCircle2, Clock3, Headphones, ShieldCheck, Sparkles, Wrench } from 'lucide-react';
import './style.css';

function App() {
  const [name, setName] = useState('Demo Customer');
  const [response, setResponse] = useState('1');
  const [details, setDetails] = useState('Washing machine making noise near City Mall');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  async function runDemo(e) {
    e.preventDefault(); setLoading(true); setError(''); setResult(null);
    try {
      const res = await fetch('/api/demo', { method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({customer_name:name, response, detail_text:details}) });
      if (!res.ok) throw new Error('The demo service could not process this request.');
      setResult(await res.json());
    } catch (err) { setError(err.message || 'Unable to connect to the service.'); }
    finally { setLoading(false); }
  }
  const workflow = result?.workflow || {};
  const extracted = workflow.extracted_details || {};
  return <div className="app-shell">
    <nav className="nav"><a className="brand" href="#"><span className="brand-mark"><Sparkles size={19}/></span> shramii<span className="brand-dot">.</span></a><div className="nav-right"><span className="live-dot"/> AI SERVICE PLATFORM</div></nav>
    <main>
      <section className="hero"><div className="eyebrow"><span/> INTELLIGENT SERVICE COORDINATION</div><h1>Service support,<br/><em>without the wait.</em></h1><p className="hero-copy">Meet your AI-powered appliance service assistant. Confirm visits, understand customer needs, and coordinate the next step — all in one place.</p><div className="hero-tags"><span><ShieldCheck size={15}/> Safety-first decisions</span><span><Activity size={15}/> Traceable workflow</span><span><Clock3 size={15}/> Smart scheduling demo</span></div></section>
      <section className="workspace">
        <div className="section-head"><div><div className="eyebrow">LIVE WORKFLOW PREVIEW</div><h2>Try the AI agent</h2></div><span className="demo-pill"><span/> INTERACTIVE DEMO</span></div>
        <div className="panel-grid">
          <form className="panel form-panel" onSubmit={runDemo}><div className="panel-title"><span className="icon-box"><Headphones size={18}/></span><div><h3>Customer interaction</h3><p>Enter a sample customer response</p></div></div>
            <label>Customer name<input value={name} onChange={e=>setName(e.target.value)} required /></label>
            <label>Customer response<select value={response} onChange={e=>setResponse(e.target.value)}><option value="1">1 — Confirm visit</option><option value="2">2 — Reschedule</option><option value="no">No response / unclear</option><option value="stop">Opt out</option></select></label>
            <label>Issue details<textarea rows="3" value={details} onChange={e=>setDetails(e.target.value)} required /></label>
            <button className="run-btn" disabled={loading}>{loading ? 'Running workflow…' : < >Run AI workflow <ArrowUpRight size={17}/></>}</button>
            {error && <p className="error">{error}</p>}
            <p className="privacy">Demo only · No real phone calls are made.</p>
          </form>
          <div className="panel result-panel"><div className="panel-title"><span className="icon-box purple"><Bot size={18}/></span><div><h3>Agent decision</h3><p>Structured workflow output</p></div></div>
            {!result && !loading ? <div className="empty"><div className="empty-icon"><Wrench size={25}/></div><h3>Ready when you are</h3><p>Run the sample workflow to see extracted details and the agent's decision appear here.</p><div className="empty-steps"><span>01 &nbsp; Understand</span><span>02 &nbsp; Extract</span><span>03 &nbsp; Decide</span></div></div> : loading ? <div className="loading-state"><span className="spinner"/>Processing customer response…</div> : <div className="output">
              <div className="decision-card"><span className="success-icon"><CheckCircle2 size={18}/></span><div><small>WORKFLOW DECISION</small><strong>{String(workflow.decision || workflow.call_status || 'Processed').replaceAll('_',' ')}</strong></div></div>
              <div className="data-list"><div><span>Customer</span><b>{result.customer}</b></div><div><span>Call status</span><b>{workflow.call_status || '—'}</b></div><div><span>Intent</span><b>{workflow.intent || '—'}</b></div><div><span>Appliance</span><b>{extracted.appliance_type || extracted.appliance || '—'}</b></div><div><span>Preferred slot</span><b>{extracted.preferred_time_slot || '—'}</b></div><div><span>Human handoff</span><b>{workflow.human_handoff ? 'Required' : 'Not required'}</b></div></div>
              <p className="reason">{workflow.decision_reason || 'Workflow completed successfully.'}</p>
            </div>}
          </div>
        </div>
      </section>
      <section className="test-coverage">
        <div className="section-head"><div><div className="eyebrow">QUALITY & VALIDATION</div><h2>Test cases</h2></div><span className="demo-pill">8 SCENARIOS</span></div>
        <p className="test-intro">The following scenarios define the expected behavior of the Shramii voice-agent workflow. They are documented as a test plan; execution results should be recorded after running each test.</p>
        <div className="test-grid">
          <article className="test-card"><div className="test-meta"><b>TC-01</b><span>Booking confirmation</span></div><h3>Customer confirms visit</h3><p><strong>Input:</strong> Customer selects “Confirm visit”.</p><p><strong>Expected:</strong> Confirmation intent is identified and the workflow records the response.</p><small>Test plan · Not yet verified here</small></article>
          <article className="test-card"><div className="test-meta"><b>TC-02</b><span>Rescheduling</span></div><h3>Customer requests a new time</h3><p><strong>Input:</strong> Customer selects “Reschedule”.</p><p><strong>Expected:</strong> Reschedule intent is identified for the next scheduling step.</p><small>Test plan · Not yet verified here</small></article>
          <article className="test-card"><div className="test-meta"><b>TC-03</b><span>No response</span></div><h3>Customer response is unclear</h3><p><strong>Input:</strong> No response or an unclear response.</p><p><strong>Expected:</strong> The workflow handles the unclear response without treating it as confirmation.</p><small>Test plan · Not yet verified here</small></article>
          <article className="test-card"><div className="test-meta"><b>TC-04</b><span>Opt out</span></div><h3>Customer declines further contact</h3><p><strong>Input:</strong> Customer selects “Opt out”.</p><p><strong>Expected:</strong> The opt-out intent is recognized and further contact is not initiated by this flow.</p><small>Test plan · Not yet verified here</small></article>
          <article className="test-card"><div className="test-meta"><b>TC-05</b><span>Detail extraction</span></div><h3>Customer describes an appliance issue</h3><p><strong>Input:</strong> Issue description with appliance and location details.</p><p><strong>Expected:</strong> Available service details are extracted into structured fields.</p><small>Test plan · Not yet verified here</small></article>
          <article className="test-card"><div className="test-meta"><b>TC-06</b><span>Missing information</span></div><h3>Required details are incomplete</h3><p><strong>Input:</strong> Customer omits an important detail such as address or preferred slot.</p><p><strong>Expected:</strong> Missing information is identified and clarification is requested.</p><small>Test plan · Not yet verified here</small></article>
          <article className="test-card"><div className="test-meta"><b>TC-07</b><span>Technician allocation</span></div><h3>No technician is available</h3><p><strong>Input:</strong> Requested slot has no available technician.</p><p><strong>Expected:</strong> The allocation workflow checks the configured waiting-list or alternative-slot path.</p><small>Test plan · Not yet verified here</small></article>
          <article className="test-card"><div className="test-meta"><b>TC-08</b><span>Human handoff</span></div><h3>Request needs human assistance</h3><p><strong>Input:</strong> A request cannot be safely resolved by the automated flow.</p><p><strong>Expected:</strong> The workflow flags the request for human follow-up.</p><small>Test plan · Not yet verified here</small></article>
        </div>
      </section>
  <section className="features"><div><span className="feature-icon"><Bot/></span><h3>Multi-agent workflow</h3><p>Dedicated agents interpret responses, extract service details, and make policy-based decisions.</p></div><div><span className="feature-icon"><ShieldCheck/></span><h3>Responsible by design</h3><p>Clear decision paths, human handoff signals, and a safety-first service experience.</p></div><div><span className="feature-icon"><Activity/></span><h3>Observable operations</h3><p>Built for traceability with LangSmith integration and structured workflow outputs.</p></div></section>
    </main>
    <footer><a className="brand" href="#"><span className="brand-mark"><Sparkles size={16}/></span> shramii<span className="brand-dot">.</span></a><span>AI-powered appliance service coordination · Prototype</span><span>Built with care.</span></footer>
  </div>;
}
createRoot(document.getElementById('root')).render(<App/>);