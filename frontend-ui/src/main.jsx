import React from 'react'
import { createRoot } from 'react-dom/client'
import { Activity, AlertTriangle, ArrowRight, BarChart3, Bell, CalendarDays, CheckCircle2, CloudSun, CloudRain, Cpu, Database, Droplets, Gauge, Leaf, Map, Play, RefreshCw, Send, Settings, SlidersHorizontal, Thermometer, Wind } from 'lucide-react'
import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { Circle, MapContainer, Popup, TileLayer } from 'react-leaflet'
import 'leaflet/dist/leaflet.css'
import './styles.css'

const fields = [
  ['temperature_c', 'Air temperature', '°C', 'number', '25'],
  ['relative_humidity_pct', 'Relative humidity', '%', 'number', '82'],
  ['leaf_wetness_hours', 'Leaf wetness duration', 'hours', 'number', '4'],
  ['soil_moisture_pct', 'Soil moisture', '%', 'number', '55'],
]

const FARM_PLOTS = [
  { name: 'Habiganj North', crop: 'Rice', position: [24.3745, 91.4156], risk: 'high', severity: 68 },
  { name: 'Narrabri West', crop: 'Wheat', position: [-30.328, 149.784], risk: 'moderate', severity: 42 },
  { name: 'Dapoli Coastal', crop: 'Tomato', position: [17.759, 73.185], risk: 'low', severity: 18 },
]
const RISK_COLORS = { low: '#6ee7b7', moderate: '#fbbf24', high: '#fb923c', critical: '#f87171' }

function FieldHealth({ saved, prediction }) {
  const risk = prediction?.risk_label ?? 'waiting'
  const riskClass = risk === 'waiting' ? 'text-slate-400' : risk === 'low' ? 'text-emerald-300' : risk === 'moderate' ? 'text-amber-300' : 'text-orange-300'
  return <section className="mt-6 grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
    {[[Gauge, 'Latest severity', prediction ? `${prediction.severity_pct}%` : '—', prediction ? 'from-emerald-300/15' : 'from-white/5'], [CloudRain, 'Relative humidity', saved ? `${saved.relative_humidity_pct}%` : '—', 'from-sky-300/15'], [Thermometer, 'Air temperature', saved ? `${saved.temperature_c}°C` : '—', 'from-amber-300/15'], [Bell, 'Risk status', risk === 'waiting' ? 'Awaiting reading' : risk, 'from-orange-300/15']].map(([Icon, label, value, tone]) => <div key={label} className={`metric-card bg-gradient-to-br ${tone} to-transparent`}><div className="flex items-center justify-between"><span className="text-xs uppercase tracking-widest text-slate-500">{label}</span><Icon size={17} className="text-slate-500" /></div><div className={`mt-3 text-2xl font-semibold capitalize ${label === 'Risk status' ? riskClass : 'text-slate-100'}`}>{value}</div></div>)}
  </section>
}

function RecentObservations({ observations }) {
  return <section className="mt-5 rounded-3xl border border-white/10 bg-[#0b241e] p-6"><div className="flex items-center justify-between"><div><div className="text-sm text-slate-400">Field log</div><h2 className="mt-1 text-xl font-semibold">Recent observations</h2></div><div className="flex items-center gap-2 text-xs text-slate-500"><CalendarDays size={14}/> Local session</div></div><div className="mt-5 overflow-x-auto"><table className="w-full min-w-[620px] text-left text-sm"><thead className="border-b border-white/10 text-xs uppercase tracking-widest text-slate-500"><tr><th className="pb-3 font-medium">Time</th><th className="pb-3 font-medium">Crop</th><th className="pb-3 font-medium">Temp</th><th className="pb-3 font-medium">Humidity</th><th className="pb-3 font-medium">Model result</th></tr></thead><tbody>{observations.length === 0 ? <tr><td colSpan="5" className="py-6 text-slate-500">No observations yet. Your first field reading will appear here.</td></tr> : observations.map((item) => <tr key={item.recorded_at} className="border-b border-white/5 last:border-0"><td className="py-3 text-slate-400">{new Date(item.recorded_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</td><td className="py-3 capitalize text-slate-200">{item.crop}</td><td className="py-3 text-slate-400">{item.temperature_c}°C</td><td className="py-3 text-slate-400">{item.relative_humidity_pct}%</td><td className="py-3"><span className={`rounded-full px-2.5 py-1 text-xs capitalize ${item.prediction?.risk_label === 'high' || item.prediction?.risk_label === 'critical' ? 'bg-orange-300/10 text-orange-200' : 'bg-emerald-300/10 text-emerald-200'}`}>{item.prediction ? `${item.prediction.risk_label} · ${item.prediction.severity_pct}%` : 'Pending'}</span></td></tr>)}</tbody></table></div></section>
}

function SimulationPage({ onBack }) {
  const [run, setRun] = React.useState(0)
  const phases = [
    { icon: Database, title: 'Telemetry intake', text: 'Forecast hours and field readings arrive as a single observation context.' },
    { icon: CheckCircle2, title: 'Validation', text: 'Bounds, missing values, timestamps, and crop stage are checked.' },
    { icon: SlidersHorizontal, title: 'Feature engineering', text: 'THDI, VPD, GDD, and PRW turn weather into disease-pressure signals.' },
    { icon: Cpu, title: 'Multi-task inference', text: 'The shared neural network estimates severity, risk class, and velocity.' },
    { icon: CheckCircle2, title: 'Field advisory', text: 'The result is translated into a practical action for the grower.' },
  ]
  React.useEffect(() => { const timer = setInterval(() => setRun((current) => current >= phases.length ? phases.length : current + 1), 1100); return () => clearInterval(timer) }, [])
  const restart = () => setRun(0)
  const logs = [
    'Received 168 hourly forecast observations for the selected plot.',
    'Telemetry schema valid · no physical-bound violations found.',
    'Computed THDI 48/72 · VPD 0.38 kPa · GDD 312 · PRW 0.86.',
    'Model heads returned severity 68.4% · high risk · velocity +4.7%/day.',
    'Advisory generated: improve airflow, isolate affected rows, reassess in 24 hours.',
  ]
  return <main className="simulation-page flex-1 p-5 sm:p-8 lg:p-12"><div className="mx-auto max-w-6xl"><button type="button" onClick={onBack} className="mb-8 flex items-center gap-2 text-sm text-emerald-300 transition hover:text-emerald-200">← Back to field console</button><div className="simulation-hero rounded-3xl border border-white/10 p-6 sm:p-9"><div className="flex flex-col justify-between gap-6 lg:flex-row lg:items-end"><div><div className="flex items-center gap-2 text-sm text-sky-200"><Play size={16} fill="currentColor"/>Interactive walkthrough · simulation mode</div><h1 className="mt-3 text-3xl font-semibold text-white sm:text-5xl">Behind the forecast</h1><p className="mt-3 max-w-2xl text-sm leading-6 text-slate-200/80">See how one real-looking field context moves through Agrometrics, from raw weather readings to a grower-ready advisory.</p></div><button type="button" onClick={restart} className="flex items-center justify-center gap-2 rounded-xl border border-white/15 bg-white/10 px-5 py-3 text-sm font-medium text-white transition hover:bg-white/15"><RefreshCw size={16}/> Restart simulation</button></div><div className="mt-8"><div className="flex justify-between text-xs text-slate-400"><span>Pipeline progress</span><span>{Math.min(run, phases.length)}/{phases.length} stages</span></div><div className="mt-2 h-2 overflow-hidden rounded-full bg-white/10"><div className="h-full rounded-full bg-gradient-to-r from-sky-300 via-emerald-300 to-amber-300 transition-all duration-700" style={{ width: `${(Math.min(run, phases.length) / phases.length) * 100}%` }}/></div></div></div>
      <div className="mt-6 grid gap-3 md:grid-cols-5">{phases.map((phase, index) => { const Icon = phase.icon; const complete = run > index; const active = run === index; return <div key={phase.title} className={`simulation-step ${complete ? 'complete' : ''} ${active ? 'active' : ''}`}><div className="flex items-center justify-between"><Icon size={18}/><span className="text-xs">{complete ? 'Done' : active ? 'Working' : `0${index + 1}`}</span></div><div className="mt-4 text-sm font-medium">{phase.title}</div></div> })}</div></div>
      <div className="mt-5 grid gap-5 lg:grid-cols-[1.05fr_.95fr]"><div className="rounded-3xl border border-white/10 bg-[#0b241e] p-6"><div className="flex items-center justify-between"><div><div className="text-sm text-slate-400">Example input context</div><h2 className="mt-1 text-xl font-semibold">Rice · flowering · Habiganj North</h2></div><span className="rounded-full bg-sky-300/10 px-3 py-1 text-xs text-sky-200">Read-only demo</span></div><div className="mt-6 grid grid-cols-2 gap-3 sm:grid-cols-4">{[['25°C','Air temp'],['88%','Humidity'],['6h','Leaf wetness'],['168h','Forecast window']].map(([value,label]) => <div className="rounded-2xl bg-white/5 p-4" key={label}><div className="text-xl font-semibold text-white">{value}</div><div className="mt-1 text-xs text-slate-500">{label}</div></div>)}</div><div className="mt-6 rounded-2xl border border-sky-300/10 bg-sky-300/5 p-4 text-sm leading-6 text-slate-300">Simulation uses representative values to explain the pipeline. No telemetry is transmitted and no database record is created from this page.</div></div><div className="rounded-3xl border border-white/10 bg-[#0b241e] p-6"><div className="text-sm text-slate-400">Processing log</div><div className="mt-4 space-y-3">{logs.map((log, index) => <div key={log} className={`flex gap-3 text-sm transition-opacity ${run > index ? 'opacity-100' : 'opacity-30'}`}><span className={`mt-1 h-2 w-2 shrink-0 rounded-full ${run > index ? 'bg-emerald-300 shadow-[0_0_10px_#6ee7b7]' : 'bg-slate-600'}`}/><span className="leading-5 text-slate-300">{log}</span></div>)}</div></div></div>
      <div className="mt-5 rounded-3xl border border-white/10 bg-[#0b241e] p-6"><div className="flex items-center gap-2 text-emerald-300"><Gauge size={18}/><span className="text-sm font-medium">What the grower receives</span></div><div className="mt-5 grid gap-4 md:grid-cols-3"><div><div className="text-xs uppercase tracking-widest text-slate-500">Severity index</div><div className="mt-2 text-3xl font-semibold">68.4<span className="text-lg text-emerald-300">%</span></div></div><div><div className="text-xs uppercase tracking-widest text-slate-500">Risk rating</div><div className="mt-2 text-3xl font-semibold text-orange-300">High</div></div><div><div className="text-xs uppercase tracking-widest text-slate-500">Velocity</div><div className="mt-2 text-3xl font-semibold">+4.7<span className="text-lg text-slate-400">%/day</span></div></div></div><div className="mt-6 flex flex-col justify-between gap-4 rounded-2xl bg-emerald-300/10 p-4 sm:flex-row sm:items-center"><div><div className="font-medium text-emerald-100">Recommended next step</div><div className="mt-1 text-sm text-emerald-100/70">Improve canopy airflow, isolate affected rows, and reassess within 24 hours.</div></div><ArrowRight size={20} className="text-emerald-300"/></div></div></main>
}

function FarmMap() {
  return <section className="mt-5 rounded-3xl border border-white/10 bg-[#0b241e] p-6"><div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-end"><div><div className="text-sm text-slate-400">Regional monitoring</div><h2 className="mt-1 text-xl font-semibold">Farm outbreak map</h2></div><div className="flex flex-wrap gap-3 text-xs text-slate-400">{Object.entries(RISK_COLORS).map(([risk, color]) => <span className="flex items-center gap-1.5" key={risk}><i className="h-2.5 w-2.5 rounded-full" style={{ background: color }}/>{risk}</span>)}</div></div><div className="mt-5 h-[360px] overflow-hidden rounded-2xl border border-white/10"><MapContainer center={[14, 100]} zoom={3} scrollWheelZoom className="h-full w-full"><TileLayer attribution="&copy; OpenStreetMap contributors" url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />{FARM_PLOTS.map((plot) => <Circle key={plot.name} center={plot.position} radius={45000} pathOptions={{ color: RISK_COLORS[plot.risk], fillColor: RISK_COLORS[plot.risk], fillOpacity: .65 }}><Popup><div className="min-w-[150px]"><strong>{plot.name}</strong><div>{plot.crop} · {plot.risk} risk</div><div>Severity: {plot.severity}%</div><button className="mt-2 rounded bg-emerald-700 px-2 py-1 text-xs text-white">Forecast plot</button></div></Popup></Circle>)}</MapContainer></div></section>
}

function RiskSummary({ saved, prediction }) {
  const humidity = Number(saved?.relative_humidity_pct ?? 0)
  const wetness = Number(saved?.leaf_wetness_hours ?? 0)
  const severity = prediction ? Number(prediction.severity_pct) : 0
  const level = prediction?.risk_label ? prediction.risk_label.charAt(0).toUpperCase() + prediction.risk_label.slice(1) : 'Low'
  const chart = Array.from({ length: 7 }, (_, index) => ({ day: `D${index + 1}`, severity: saved ? Math.max(0, Math.round(severity - (6 - index) * 2 + Math.sin(index) * 2)) : 0 }))
  return <section className="mt-5 grid gap-5 xl:grid-cols-[280px_minmax(0,1fr)_280px]">
    <div className="rounded-3xl border border-white/10 bg-[#0b241e] p-6"><div className="text-sm text-slate-400">Severity index</div><div className="mx-auto mt-5 grid h-44 w-44 place-items-center rounded-full" style={{ background: `conic-gradient(#6ee7b7 ${severity}%, rgba(255,255,255,.08) 0)` }}><div className="grid h-36 w-36 place-items-center rounded-full bg-[#0b241e]"><div className="text-center"><div className="text-4xl font-semibold">{severity}<span className="text-lg text-emerald-300">%</span></div><div className="mt-1 text-xs text-slate-500">{saved ? 'latest estimate' : 'awaiting input'}</div></div></div></div></div>
    <div className="rounded-3xl border border-white/10 bg-[#0b241e] p-6"><div className="flex items-center justify-between"><div><div className="text-sm text-slate-400">Seven-day trajectory</div><div className="mt-1 text-xl font-semibold">Progression outlook</div></div><div className="rounded-full bg-amber-300/10 px-3 py-1 text-xs text-amber-200">{saved ? `${level} risk` : 'No forecast'}</div></div><div className="mt-5 h-44"><ResponsiveContainer width="100%" height="100%"><AreaChart data={chart}><defs><linearGradient id="severityFill" x1="0" y1="0" x2="0" y2="1"><stop offset="5%" stopColor="#6ee7b7" stopOpacity={.35}/><stop offset="95%" stopColor="#6ee7b7" stopOpacity={0}/></linearGradient></defs><CartesianGrid stroke="rgba(255,255,255,.08)" vertical={false}/><XAxis dataKey="day" stroke="#64748b" tickLine={false} axisLine={false}/><YAxis domain={[0, 100]} stroke="#64748b" tickLine={false} axisLine={false}/><Tooltip contentStyle={{ background: '#102d25', border: '1px solid rgba(255,255,255,.1)', borderRadius: 12 }}/><Area type="monotone" dataKey="severity" stroke="#6ee7b7" fill="url(#severityFill)" strokeWidth={2}/></AreaChart></ResponsiveContainer></div></div>
    <div className="recommended-card rounded-3xl border border-emerald-300/15 bg-emerald-300/5 p-6"><div className="flex items-center gap-2 text-emerald-300"><CheckCircle2 size={18}/><span className="text-sm font-medium">Recommended next steps</span></div><div className="mt-4 text-xl font-semibold">{prediction ? `${level} response` : 'Start with a field reading'}</div><ul className="mt-3 space-y-2 text-sm leading-6 text-slate-300"><li className="flex gap-2"><span className="text-amber-300">01</span><span>{!prediction ? 'Capture temperature, humidity, wetness, and soil moisture.' : level === 'Low' ? 'Continue routine scouting and field sanitation.' : 'Improve canopy airflow around affected rows.'}</span></li><li className="flex gap-2"><span className="text-amber-300">02</span><span>{!prediction ? 'Run the ML analysis to receive a risk-specific advisory.' : level === 'Low' ? 'Recheck the plot during the next scouting round.' : level === 'Moderate' ? 'Reassess the plot within 48 hours.' : 'Isolate affected rows and contact your agronomist.'}</span></li><li className="flex gap-2"><span className="text-amber-300">03</span><span>{prediction ? `Track progression velocity ${prediction.velocity}.` : 'Use the Simulation page to understand the forecast pipeline.'}</span></li></ul></div>
  </section>
}

function App() {
  const [telemetry, setTelemetry] = React.useState({ crop: 'rice', crop_stage: 'flowering', ...Object.fromEntries(fields.map(([key, , , , value]) => [key, value])) })
  const [saved, setSaved] = React.useState(null)
  const [prediction, setPrediction] = React.useState(null)
  const [observations, setObservations] = React.useState([])
  const [isPredicting, setIsPredicting] = React.useState(false)
  const [error, setError] = React.useState('')
  const [activeNav, setActiveNav] = React.useState('Overview')
  const update = (key, value) => setTelemetry((current) => ({ ...current, [key]: value }))
  const submit = async (event) => {
    event.preventDefault()
    setError('')
    setIsPredicting(true)
    const reading = { ...telemetry, temperature_c: Number(telemetry.temperature_c), relative_humidity_pct: Number(telemetry.relative_humidity_pct), soil_moisture_pct: Number(telemetry.soil_moisture_pct), leaf_wetness_hours: Number(telemetry.leaf_wetness_hours), recorded_at: new Date().toISOString() }
    try {
      const response = await fetch('http://localhost:5000/predict', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(reading) })
      if (!response.ok) throw new Error('The model service returned an error')
      const result = await response.json()
      const observation = { ...reading, prediction: result }
      setSaved(reading); setPrediction(result); setObservations((current) => [observation, ...current].slice(0, 6))
    } catch (requestError) {
      setSaved(reading)
      setError('The reading was captured, but the model service could not be reached. Check that the ML container is running.')
    } finally { setIsPredicting(false) }
  }
  const navigate = (label) => {
    setActiveNav(label)
    if (label === 'Simulation') return
    const target = label === 'Overview' ? 'overview' : label === 'Telemetry' ? 'telemetry' : label === 'Farm plots' ? 'farm-plots' : label === 'Forecasts' ? 'forecasts' : 'settings'
    document.getElementById(target)?.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }

  return <div className="min-h-screen bg-[#071a16] text-slate-100">
    <header className="site-header sticky top-0 z-40 border-b border-white/10 px-5 py-3 sm:px-8 lg:px-12">
      <div className="mx-auto flex max-w-[1500px] flex-wrap items-center gap-4 lg:flex-nowrap">
        <div className="flex min-w-max items-center gap-3"><div className="india-stripe" aria-hidden="true"><span /><span /><span /></div><div className="brand-mark"><img src="/iit-bhubaneswar-logo.png" alt="IIT Bhubaneswar logo" /></div><div><div className="font-semibold tracking-wide">Agrometrics</div><div className="text-xs text-emerald-200/60">भारत · India agri-intelligence</div></div></div>
        <nav className="order-3 flex w-full items-center gap-1 overflow-x-auto border-t border-white/10 pt-3 lg:order-none lg:ml-auto lg:w-auto lg:border-0 lg:pt-0">
          {[[BarChart3, 'Overview'], [Activity, 'Telemetry'], [Map, 'Farm plots'], [CloudSun, 'Forecasts'], [Play, 'Simulation'], [Settings, 'Settings']].map(([Icon, label]) => <button type="button" onClick={() => label === 'Simulation' ? setActiveNav('Simulation') : navigate(label)} key={label} className={`flex shrink-0 items-center gap-2 rounded-xl px-3 py-2.5 text-sm transition hover:bg-white/10 ${activeNav === label ? 'bg-emerald-400 text-[#071a16] shadow-lg shadow-emerald-900/20 hover:bg-emerald-300' : 'text-slate-400'}`}><Icon size={16} />{label}</button>)}
        </nav>
        <div className="ml-auto hidden items-center gap-2 rounded-full border border-emerald-300/15 bg-emerald-300/5 px-3 py-2 text-xs text-emerald-200 sm:flex"><span className="h-2 w-2 rounded-full bg-emerald-300 shadow-[0_0_10px_#6ee7b7]" />ML service online</div>
      </div>
    </header>
    {activeNav === 'Simulation' ? <SimulationPage onBack={() => setActiveNav('Overview')} /> : <main id="overview" className="dashboard-main flex-1 p-5 sm:p-8 lg:p-12"><header className="hero-panel flex flex-col justify-between gap-4 rounded-3xl p-6 sm:flex-row sm:items-end sm:p-8"><div><div className="flex items-center gap-2 text-sm text-emerald-200"><span className="season-dot" />Kharif intelligence · Eastern India</div><h1 className="mt-3 text-3xl font-semibold tracking-tight text-white sm:text-4xl">Microclimate console</h1><p className="mt-2 max-w-xl text-sm text-slate-200/80">A field-ready disease early-warning system for India’s growers.</p></div><div className="india-badge"><span className="chakra">✦</span><span>IIIT Bhubaneswar · BTP</span></div></header>
      <section id="telemetry" className="mt-10 grid scroll-mt-6 gap-5 xl:grid-cols-[minmax(0,1fr)_300px]"><div className="rounded-3xl border border-white/10 bg-[#0b241e] p-6 shadow-2xl shadow-black/10 sm:p-8"><div className="flex items-start justify-between gap-4"><div><div className="flex items-center gap-2 text-emerald-300"><Leaf size={18} /><span className="text-sm font-medium">Manual telemetry</span></div><h2 className="mt-3 text-2xl font-semibold">Log a field observation</h2><p className="mt-1 text-sm text-slate-400">Values are checked against the physical telemetry bounds.</p></div><div className="hidden rounded-2xl bg-emerald-400/10 p-3 text-emerald-300 sm:block"><CloudSun size={25} /></div></div>
        <form onSubmit={submit} className="mt-8 space-y-6"><div className="grid gap-5 sm:grid-cols-2"><label className="field"><span>Crop type</span><select value={telemetry.crop} onChange={(e) => update('crop', e.target.value)}><option>rice</option><option>wheat</option><option>tomato</option><option>potato</option></select></label><label className="field"><span>Crop stage</span><select value={telemetry.crop_stage} onChange={(e) => update('crop_stage', e.target.value)}><option>seedling</option><option>vegetative</option><option>flowering</option><option>fruiting</option><option>maturity</option></select></label>{fields.map(([key, label, unit, type]) => <label className="field" key={key}><span>{label}<small>{unit}</small></span><input required type={type} min={key === 'temperature_c' ? -10 : 0} max={key === 'temperature_c' ? 60 : key === 'leaf_wetness_hours' ? 24 : 100} step="0.1" value={telemetry[key]} onChange={(e) => update(key, e.target.value)} /></label>)}</div><button disabled={isPredicting} className="flex w-full items-center justify-center gap-2 rounded-xl bg-emerald-300 px-5 py-3 font-semibold text-[#071a16] transition hover:bg-emerald-200 disabled:cursor-wait disabled:opacity-60" type="submit">{isPredicting ? <><RefreshCw size={17} className="animate-spin"/> Analysing field conditions…</> : <><Send size={17}/> Analyse this observation</>}</button></form>
      </div><div className="space-y-5"><div className="rounded-3xl border border-amber-300/15 bg-amber-300/5 p-6"><div className="flex items-center gap-2 text-amber-200"><AlertTriangle size={18} /><span className="text-sm font-medium">Why it matters</span></div><p className="mt-4 text-sm leading-6 text-slate-300">Temperature and humidity windows can create an infection-friendly microclimate days before visible crop damage.</p></div><div className="rounded-3xl border border-white/10 bg-[#0b241e] p-6"><div className="text-xs uppercase tracking-widest text-slate-500">Next step</div><p className="mt-3 text-sm leading-6 text-slate-300">Once captured, this observation can be sent to the multi-task model for severity, risk, and velocity estimates.</p></div></div></section>
      <div id="forecasts" className="scroll-mt-6"><RiskSummary saved={saved} /></div>
      <div id="farm-plots" className="scroll-mt-6"><FarmMap /></div>
      <section id="settings" className="mt-5 scroll-mt-6 rounded-3xl border border-white/10 bg-[#0b241e] p-6"><div className="text-sm text-slate-400">Settings</div><h2 className="mt-1 text-xl font-semibold">Platform configuration</h2><div className="mt-4 grid gap-3 text-sm text-slate-300 sm:grid-cols-3"><div className="rounded-xl bg-white/5 p-4">ML service <span className="float-right text-emerald-300">Connected</span></div><div className="rounded-xl bg-white/5 p-4">Backend API <span className="float-right text-emerald-300">Connected</span></div><div className="rounded-xl bg-white/5 p-4">Data pipeline <span className="float-right text-emerald-300">Ready</span></div></div></section>
      {error && <div className="mt-5 rounded-2xl border border-orange-300/20 bg-orange-300/10 p-4 text-sm text-orange-100">{error}</div>}
      {saved && !error && <div className="mt-5 rounded-2xl border border-emerald-300/20 bg-emerald-300/10 p-4 text-sm text-emerald-100">Reading analysed successfully. The cards above now reflect the live model response.</div>}
      <FieldHealth saved={saved} prediction={prediction} />
      <RecentObservations observations={observations} />
    </main>}
  </div>
}

createRoot(document.getElementById('root')).render(<App />)

