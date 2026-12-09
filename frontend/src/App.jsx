import {useEffect,useState} from 'react'
import {Link,NavLink,Route,Routes,useLocation} from 'react-router-dom'
import {Activity,ArrowUpRight,ChartNoAxesCombined,ClipboardList,FlaskConical,GraduationCap,History,House,LayoutDashboard,Menu,Moon,ScanLine,Sun,Upload, X} from 'lucide-react'
import Home from './pages/Home'
import Dashboard from './pages/Dashboard'
import Predict from './pages/Predict'
import BatchPredict from './pages/BatchPredict'
import StudentHistory from './pages/StudentHistory'
import PerformanceAnalysis from './pages/PerformanceAnalysis'
import ImprovementPlan from './pages/ImprovementPlan'
import WhatIfAnalysis from './pages/WhatIfAnalysis'
import ModelPerformance from './pages/ModelPerformance'
import {useQuery} from './components/Async'
import {get} from './services/api'

const links=[
  ['Overview','/',House,Home],['Dashboard','/dashboard',LayoutDashboard,Dashboard],
  ['Score prediction','/predict',ScanLine,Predict],['Batch prediction','/batch',Upload,BatchPredict],
  ['Student history','/history',History,StudentHistory],['Performance analysis','/analysis',ChartNoAxesCombined,PerformanceAnalysis],
  ['Improvement plan','/plan',ClipboardList,ImprovementPlan],['What-if analysis','/what-if',FlaskConical,WhatIfAnalysis],
  ['Model performance','/model',Activity,ModelPerformance],
]
export default function App(){
  const [dark,setDark]=useState(()=>localStorage.getItem('edupredict-theme')==='dark')
  const [open,setOpen]=useState(false)
  const location=useLocation()
  const health=useQuery(()=>get('/health'),[])
  useEffect(()=>{document.documentElement.dataset.theme=dark?'dark':'light';localStorage.setItem('edupredict-theme',dark?'dark':'light')},[dark])
  useEffect(()=>{window.scrollTo(0,0)},[location.pathname])
  const current=links.find(link=>link[1]===location.pathname)?.[0]
  return <div className="shell">
    {open&&<button className="overlay" aria-label="Close navigation" onClick={()=>setOpen(false)}/>}
    <aside className={'sidebar '+(open?'open':'')}><Link to="/" className="brand" onClick={()=>setOpen(false)}><span><GraduationCap size={25}/></span>EduPredict <b>AI</b></Link>
      <nav aria-label="Main navigation">{links.map(([name,path,Icon],index)=><div key={path}>
      {[0,2,5].includes(index)&&<p className="nav-group">{index===0?'Workspace':index===2?'Predictions':'Intelligence'}</p>}
      <NavLink to={path} end={path==='/'} onClick={()=>setOpen(false)}><Icon size={18}/>{name}</NavLink></div>)}</nav>
      <div className="sidebar-footer"><div className="avatar">RY</div><div><strong>Rishabh Yadav</strong><small>Portfolio project</small></div></div>
    </aside>
    <div className="workspace"><header className="topbar"><div><button className="menu outline" aria-label={open?'Close navigation':'Open navigation'} onClick={()=>setOpen(!open)}>{open?<X size={18}/>:<Menu size={18}/>}</button><span>{current}</span></div>
      <div className="top-actions"><span className={'connection '+(health.data?'online':'')}><i/>{health.data?'API connected':health.loading?'Connecting':'API unavailable'}</span>
      <button className="outline theme" aria-label={dark?'Switch to light mode':'Switch to dark mode'} onClick={()=>setDark(!dark)}>{dark?<Sun size={18}/>:<Moon size={18}/>}</button></div></header>
    <main><Routes>{links.map(([,path,,Page])=><Route key={path} path={path} element={<Page publicDemo={health.data?.public_demo}/>}/>)}
      <Route path="*" element={<div className="card"><h1>Page unavailable</h1><Link to="/">Go to overview <ArrowUpRight size={15}/></Link></div>}/></Routes></main>
    <footer className="disclaimer">Educational demonstration. Use actual assessments and teacher judgment for academic decisions. {health.data?.public_demo&&'Hosted predictions are temporary. Use sample data only.'}</footer>
    </div></div>
}

