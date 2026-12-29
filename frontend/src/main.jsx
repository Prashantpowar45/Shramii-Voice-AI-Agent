import React, { useState } from 'react';
import { createRoot } from 'react-dom/client';
import { Activity, ArrowUpRight, Bot, CheckCircle2, Clock3, Headphones, ShieldCheck, Sparkles, Wrench, Search } from 'lucide-react';
import './style.css';

const api = async (url, options={}) => {
  const res = await fetch(url, {...options, headers:{'Content-Type':'application/json', ...(options.headers||{})}});
  const data = await res.json().catch(()=>({detail:'Unexpected server response'}));
  if(!res.ok) throw new Error(data.detail || 'Request failed');
  return data;
};
function App() {
  const [page,setPage]=useState('request'), [name,setName]=useState(''), [phone,setPhone]=useState(''), [response,setResponse]=useState('1'), [details,setDetails]=useState('Washing machine making noise near City Mall morning'), [visitDate,setVisitDate]=useState(''), [result,setResult]=useState(null), [loading,setLoading]=useState(false), [error,setError]=useState('');
  const [question,setQuestion]=useState('What are your service hours?'), [faq,setFaq]=useState(null);
  async function submit(e){e.preventDefault();setLoading(true);setError('');setResult(null);try{setResult(await api('/api/service-requests',{method:'POST',body:JSON.stringify({customer_name:name,phone,response,detail_text:details,visit_date:visitDate||null})}));}catch(x){setError(x.message)}finally{setLoading(false)}}
  async function ask(e){e.preventDefault();setFaq(null);setError('');try{setFaq(await api('/api/faq',{method:'POST',body:JSON.stringify({question})}))}catch(x){setError(x.message)}}
  const workflow=result?.workflow||{}, extracted=workflow.extracted_details||{};
  return <div className="app-shell">
    <nav className="nav"><a className="brand" href="#"><span className="brand-mark"><Sparkles size={19}/></span> shramii<span className="brand-dot">.</span></a><div className="nav-right"><span className="live-dot"/> SERVICE OPERATIONS</div></nav>
    <main>
      <section className="hero"><div className="eyebrow"><span/> APPLIANCE SERVICE COORDINATION</div><h1>Service support,<br/><em>without the wait.</em></h1><p className="hero-copy">Submit a service request, get an AI-assisted decision, find approved FAQ answers and manage technician operations.</p><div className="hero-tags"><span><ShieldCheck size={15}/> Safety-first decisions</span><span><Activity size={15}/> Traceable workflow</span><span><Clock3 size={15}/> Technician scheduling</span></div></section>
      <section className="workspace">
        <div className="section-head"><div><div className="eyebrow">SHRAMII WORKSPACE</div><h2>Operations console</h2></div><span className="demo-pill"><span/> SIMULATED INTERACTION</span></div>
        <div className="tabs">
          <button className={page==='request'?'active':''} onClick={()=>setPage('request')}><Headphones size={15}/> Service request</button>
          <button className={page==='faq'?'active':''} onClick={()=>setPage('faq')}><Search size={15}/> FAQ assistant</button>
        </div>
        {page==='request'&&<div className="panel-grid">
          <form className="panel form-panel" onSubmit={submit}><div className="panel-title"><span className="icon-box"><Headphones size={18}/></span><div><h3>New customer request</h3><p>Submit a simulated customer interaction</p></div></div>
            <label>Customer name<input value={name} onChange={e=>setName(e.target.value)} required minLength="2" placeholder="Full name"/></label>
            <label>Phone number<input value={phone} onChange={e=>setPhone(e.target.value)} placeholder="+91…" required minLength="7"/></label>
            <label>Customer response<select value={response} onChange={e=>setResponse(e.target.value)}><option value="1">1 — Confirm visit</option><option value="2">2 — Cancel visit</option><option value="3">3 — Reschedule visit</option><option value="no answer">No answer</option><option value="Do not call me again">Opt out / Do not call</option></select></label>
            <label>Issue, appliance and location<textarea rows="3" value={details} onChange={e=>setDetails(e.target.value)} required/></label>
            <label>Preferred visit date<input type="date" value={visitDate} onChange={e=>setVisitDate(e.target.value)}/></label>
            <button className="run-btn" disabled={loading}>{loading?'Processing…':<>Process service request <ArrowUpRight size={17}/></>}</button>
            <p className="privacy">Simulated interaction · No real phone calls are made.</p>{error&&<p className="error">{error}</p>}
          </form>
          <div className="panel result-panel"><div className="panel-title"><span className="icon-box purple"><Bot size={18}/></span><div><h3>Agent decision</h3><p>Decision and persisted record IDs</p></div></div>
            {!result?<div className="empty"><div className="empty-icon"><Wrench size={25}/></div><h3>Ready for a request</h3><p>Submit a customer request to run the agents and save the outcome.</p><div className="empty-steps"><span>01 Understand</span><span>02 Extract</span><span>03 Decide</span><span>04 Persist</span></div></div>:<div className="output"><div className="decision-card"><span className="success-icon"><CheckCircle2 size={18}/></span><div><small>WORKFLOW DECISION</small><strong>{String(workflow.decision||workflow.call_status||'Processed').replaceAll('_',' ')}</strong></div></div><div className="data-list">{[['Customer',name],['Call status',workflow.call_status],['Intent',workflow.intent],['Appliance',extracted.appliance],['Preferred slot',extracted.preferred_time_slot],['Human handoff',workflow.human_handoff?'Required':'Not required'],['Request ID',result.records?.request_id],['Decision ID',result.records?.decision_id],['Booking',result.booking?.status||'Not booked']].map(([k,v])=><div key={k}><span>{k}</span><b>{v||'—'}</b></div>)}</div><p className="reason">{workflow.decision_reason||'Workflow completed.'}</p><p className="reason">{result.message}</p>{result.booking&&<p className="reason">Booking status: {result.booking.status||'—'} · Technician: {result.booking.technician_id||'—'} · Slot: {result.booking.time_slot||'—'}</p>}</div>}
          </div>
        </div>}
        {page==='faq'&&<div className="panel-grid"><form className="panel form-panel" onSubmit={ask}><div className="panel-title"><span className="icon-box"><Bot size={18}/></span><div><h3>Approved knowledge assistant</h3><p>Grounded answers from the Shramii FAQ</p></div></div><label>Your question<textarea rows="4" value={question} onChange={e=>setQuestion(e.target.value)} required minLength="3"/></label><button className="run-btn">Search approved FAQ <Search size={16}/></button></form><div className="panel">{!faq?<div className="empty"><div className="empty-icon"><Search size={25}/></div><h3>Ask a service question</h3><p>Answers are limited to approved knowledge-base content. Unknown questions are flagged for a human team member.</p></div>:<><div className="decision-card"><CheckCircle2 size={18}/><div><small>FAQ RESULT</small><strong>{faq.found?'Verified answer':'Human follow-up required'}</strong></div></div><p className="reason">{faq.answer}</p><p className="privacy">Source: {faq.source||'No approved source found'}</p></>}</div></div>}

      </section>
      <section className="features"><div><span className="feature-icon"><Bot/></span><h3>Multi-agent workflow</h3><p>Customer response interpretation, detail extraction and policy-based decisions.</p></div><div><span className="feature-icon"><ShieldCheck/></span><h3>Human oversight</h3><p>Urgent or ambiguous requests are held for human review.</p></div><div><span className="feature-icon"><Activity/></span><h3>Persistent operations</h3><p>Customers, calls, decisions, appointments and waitlist records.</p></div></section>
    </main><footer><a className="brand" href="#"><span className="brand-mark"><Sparkles size={16}/></span> shramii<span className="brand-dot">.</span></a><span>AI-assisted appliance service operations</span><span>Simulated calls · No telephony configured</span></footer>
  </div>;
}
createRoot(document.getElementById('root')).render(<App/>);
