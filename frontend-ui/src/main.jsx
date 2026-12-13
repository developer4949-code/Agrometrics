import React from 'react'
import { createRoot } from 'react-dom/client'
import { Activity, AlertTriangle, BarChart3, CheckCircle2, CloudSun, Droplets, Leaf, Map, Settings } from 'lucide-react'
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

function FarmMap() {
  return <section className="mt-5 rounded-3xl border border-white/10 bg-[#0b241e] p-6"><div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-end"><div><div className="text-sm text-slate-400">Regional monitoring</div><h2 className="mt-1 text-xl font-semibold">Farm outbreak map</h2></div><div className="flex flex-wrap gap-3 text-xs text-slate-400">{Object.entries(RISK_COLORS).map(([risk, color]) => <span className="flex items-center gap-1.5" key={risk}><i className="h-2.5 w-2.5 rounded-full" style={{ background: color }}/>{risk}</span>)}</div></div><div className="mt-5 h-[360px] overflow-hidden rounded-2xl border border-white/10"><MapContainer center={[14, 100]} zoom={3} scrollWheelZoom className="h-full w-full"><TileLayer attribution="&copy; OpenStreetMap contributors" url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />{FARM_PLOTS.map((plot) => <Circle key={plot.name} center={plot.position} radius={45000} pathOptions={{ color: RISK_COLORS[plot.risk], fillColor: RISK_COLORS[plot.risk], fillOpacity: .65 }}><Popup><div className="min-w-[150px]"><strong>{plot.name}</strong><div>{plot.crop} · {plot.risk} risk</div><div>Severity: {plot.severity}%</div><button className="mt-2 rounded bg-emerald-700 px-2 py-1 text-xs text-white">Forecast plot</button></div></Popup></Circle>)}</MapContainer></div></section>
}

function RiskSummary({ saved }) {
  const humidity = Number(saved?.relative_humidity_pct ?? 0)
  const wetness = Number(saved?.leaf_wetness_hours ?? 0)
  const severity = saved ? Math.min(100, Math.round(humidity * 0.55 + wetness * 2.4)) : 0
  const level = severity >= 75 ? 'Critical' : severity >= 50 ? 'High' : severity >= 25 ? 'Moderate' : 'Low'
  const chart = Array.from({ length: 7 }, (_, index) => ({ day: `D${index + 1}`, severity: saved ? Math.max(0, Math.round(severity - (6 - index) * 2 + Math.sin(index) * 2)) : 0 }))
  return <section className="mt-5 grid gap-5 xl:grid-cols-[280px_minmax(0,1fr)_280px]">
    <div className="rounded-3xl border border-white/10 bg-[#0b241e] p-6"><div className="text-sm text-slate-400">Severity index</div><div className="mx-auto mt-5 grid h-44 w-44 place-items-center rounded-full" style={{ background: `conic-gradient(#6ee7b7 ${severity}%, rgba(255,255,255,.08) 0)` }}><div className="grid h-36 w-36 place-items-center rounded-full bg-[#0b241e]"><div className="text-center"><div className="text-4xl font-semibold">{severity}<span className="text-lg text-emerald-300">%</span></div><div className="mt-1 text-xs text-slate-500">{saved ? 'latest estimate' : 'awaiting input'}</div></div></div></div></div>
    <div className="rounded-3xl border border-white/10 bg-[#0b241e] p-6"><div className="flex items-center justify-between"><div><div className="text-sm text-slate-400">Seven-day trajectory</div><div className="mt-1 text-xl font-semibold">Progression outlook</div></div><div className="rounded-full bg-amber-300/10 px-3 py-1 text-xs text-amber-200">{saved ? `${level} risk` : 'No forecast'}</div></div><div className="mt-5 h-44"><ResponsiveContainer width="100%" height="100%"><AreaChart data={chart}><defs><linearGradient id="severityFill" x1="0" y1="0" x2="0" y2="1"><stop offset="5%" stopColor="#6ee7b7" stopOpacity={.35}/><stop offset="95%" stopColor="#6ee7b7" stopOpacity={0}/></linearGradient></defs><CartesianGrid stroke="rgba(255,255,255,.08)" vertical={false}/><XAxis dataKey="day" stroke="#64748b" tickLine={false} axisLine={false}/><YAxis domain={[0, 100]} stroke="#64748b" tickLine={false} axisLine={false}/><Tooltip contentStyle={{ background: '#102d25', border: '1px solid rgba(255,255,255,.1)', borderRadius: 12 }}/><Area type="monotone" dataKey="severity" stroke="#6ee7b7" fill="url(#severityFill)" strokeWidth={2}/></AreaChart></ResponsiveContainer></div></div>
    <div className="rounded-3xl border border-emerald-300/15 bg-emerald-300/5 p-6"><div className="flex items-center gap-2 text-emerald-300"><CheckCircle2 size={18}/><span className="text-sm font-medium">Prescriptive advisory</span></div><div className="mt-4 text-xl font-semibold">{level} response</div><p className="mt-2 text-sm leading-6 text-slate-300">{!saved ? 'Capture telemetry to receive an actionable treatment recommendation.' : level === 'Low' ? 'Continue routine scouting and field sanitation.' : level === 'Moderate' ? 'Improve canopy airflow and reassess within 48 hours.' : 'Isolate affected rows and contact your agronomist.'}</p><div className="mt-5 flex items-center gap-2 text-xs text-emerald-200/70"><Droplets size={14}/>Velocity will be supplied by the ML service</div></div>
  </section>
}

function App() {
  const [telemetry, setTelemetry] = React.useState({ crop: 'rice', crop_stage: 'flowering', ...Object.fromEntries(fields.map(([key, , , , value]) => [key, value])) })
  const [saved, setSaved] = React.useState(null)
  const [activeNav, setActiveNav] = React.useState('Overview')
  const update = (key, value) => setTelemetry((current) => ({ ...current, [key]: value }))
  const submit = (event) => { event.preventDefault(); setSaved({ ...telemetry, recorded_at: new Date().toISOString() }) }
  const navigate = (label) => {
    setActiveNav(label)
    const target = label === 'Overview' ? 'overview' : label === 'Telemetry' ? 'telemetry' : label === 'Farm plots' ? 'farm-plots' : label === 'Forecasts' ? 'forecasts' : 'settings'
    document.getElementById(target)?.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }

  return <div className="min-h-screen bg-[#071a16] text-slate-100 lg:flex">
    <aside className="border-b border-white/10 bg-[#071f1a] p-5 lg:flex lg:min-h-screen lg:w-72 lg:flex-col lg:border-b-0 lg:border-r">
      <div className="india-stripe" aria-hidden="true"><span /><span /><span /></div><div className="flex items-center gap-3"><div className="brand-mark"><img src="/iit-bhubaneswar-logo.png" alt="IIT Bhubaneswar logo" /></div><div><div className="font-semibold tracking-wide">Agrometrics</div><div className="text-xs text-emerald-200/60">भारत · India agri-intelligence</div></div></div>
      <nav className="mt-8 grid grid-cols-2 gap-2 lg:block lg:space-y-2">
        {[[BarChart3, 'Overview'], [Activity, 'Telemetry'], [Map, 'Farm plots'], [CloudSun, 'Forecasts'], [Settings, 'Settings']].map(([Icon, label]) => <button type="button" onClick={() => navigate(label)} key={label} className={`flex w-full items-center gap-3 rounded-xl px-4 py-3 text-left text-sm transition hover:bg-white/10 ${activeNav === label ? 'bg-emerald-400 text-[#071a16] hover:bg-emerald-300' : 'text-slate-400'}`}><Icon size={17} />{label}</button>)}
      </nav>
      <div className="mt-auto hidden rounded-2xl border border-emerald-300/10 bg-gradient-to-br from-emerald-300/10 to-sky-300/5 p-4 lg:block"><div className="text-xs uppercase tracking-widest text-emerald-300/60">System status</div><div className="mt-3 flex items-center gap-2 text-sm"><span className="h-2 w-2 rounded-full bg-emerald-300 shadow-[0_0_10px_#6ee7b7]" />ML service online</div><div className="mt-3 text-xs text-slate-500">Built for India’s farms</div></div>
    </aside>
    <main id="overview" className="dashboard-main flex-1 p-5 sm:p-8 lg:p-12"><header className="hero-panel flex flex-col justify-between gap-4 rounded-3xl p-6 sm:flex-row sm:items-end sm:p-8"><div><div className="flex items-center gap-2 text-sm text-emerald-200"><span className="season-dot" />Kharif intelligence · Eastern India</div><h1 className="mt-3 text-3xl font-semibold tracking-tight text-white sm:text-4xl">Microclimate console</h1><p className="mt-2 max-w-xl text-sm text-slate-200/80">A field-ready disease early-warning system for India’s growers.</p></div><div className="india-badge"><span className="chakra">✦</span><span>IIIT Bhubaneswar · BTP</span></div></header>
      <section id="telemetry" className="mt-10 grid scroll-mt-6 gap-5 xl:grid-cols-[minmax(0,1fr)_300px]"><div className="rounded-3xl border border-white/10 bg-[#0b241e] p-6 shadow-2xl shadow-black/10 sm:p-8"><div className="flex items-start justify-between gap-4"><div><div className="flex items-center gap-2 text-emerald-300"><Leaf size={18} /><span className="text-sm font-medium">Manual telemetry</span></div><h2 className="mt-3 text-2xl font-semibold">Log a field observation</h2><p className="mt-1 text-sm text-slate-400">Values are checked against the physical telemetry bounds.</p></div><div className="hidden rounded-2xl bg-emerald-400/10 p-3 text-emerald-300 sm:block"><CloudSun size={25} /></div></div>
        <form onSubmit={submit} className="mt-8 space-y-6"><div className="grid gap-5 sm:grid-cols-2"><label className="field"><span>Crop type</span><select value={telemetry.crop} onChange={(e) => update('crop', e.target.value)}><option>rice</option><option>wheat</option><option>tomato</option><option>potato</option></select></label><label className="field"><span>Crop stage</span><select value={telemetry.crop_stage} onChange={(e) => update('crop_stage', e.target.value)}><option>seedling</option><option>vegetative</option><option>flowering</option><option>fruiting</option><option>maturity</option></select></label>{fields.map(([key, label, unit, type]) => <label className="field" key={key}><span>{label}<small>{unit}</small></span><input required type={type} min={key === 'temperature_c' ? -10 : 0} max={key === 'temperature_c' ? 60 : key === 'leaf_wetness_hours' ? 24 : 100} step="0.1" value={telemetry[key]} onChange={(e) => update(key, e.target.value)} /></label>)}</div><button className="w-full rounded-xl bg-emerald-300 px-5 py-3 font-semibold text-[#071a16] transition hover:bg-emerald-200" type="submit">Save telemetry observation</button></form>
      </div><div className="space-y-5"><div className="rounded-3xl border border-amber-300/15 bg-amber-300/5 p-6"><div className="flex items-center gap-2 text-amber-200"><AlertTriangle size={18} /><span className="text-sm font-medium">Why it matters</span></div><p className="mt-4 text-sm leading-6 text-slate-300">Temperature and humidity windows can create an infection-friendly microclimate days before visible crop damage.</p></div><div className="rounded-3xl border border-white/10 bg-[#0b241e] p-6"><div className="text-xs uppercase tracking-widest text-slate-500">Next step</div><p className="mt-3 text-sm leading-6 text-slate-300">Once captured, this observation can be sent to the multi-task model for severity, risk, and velocity estimates.</p></div></div></section>
      <div id="forecasts" className="scroll-mt-6"><RiskSummary saved={saved} /></div>
      <div id="farm-plots" className="scroll-mt-6"><FarmMap /></div>
      <section id="settings" className="mt-5 scroll-mt-6 rounded-3xl border border-white/10 bg-[#0b241e] p-6"><div className="text-sm text-slate-400">Settings</div><h2 className="mt-1 text-xl font-semibold">Platform configuration</h2><div className="mt-4 grid gap-3 text-sm text-slate-300 sm:grid-cols-3"><div className="rounded-xl bg-white/5 p-4">ML service <span className="float-right text-emerald-300">Connected</span></div><div className="rounded-xl bg-white/5 p-4">Backend API <span className="float-right text-emerald-300">Connected</span></div><div className="rounded-xl bg-white/5 p-4">Data pipeline <span className="float-right text-emerald-300">Ready</span></div></div></section>
      {saved && <div className="mt-5 rounded-2xl border border-emerald-300/20 bg-emerald-300/10 p-4 text-sm text-emerald-100">Telemetry observation saved locally and ready for model inference.</div>}
    </main>
  </div>
}

createRoot(document.getElementById('root')).render(<App />)

