import {Activity,ArrowRight,BookOpen,CalendarCheck,ChartNoAxesCombined,Clock,GraduationCap,Target,Users} from 'lucide-react'
import {Link} from 'react-router-dom'
import {Bars,Points,Trend,distribution} from '../components/Charts'
import {Filters,Records,useFilters} from '../components/Records'
import {Feedback,useQuery} from '../components/Async'
import {categories,format,get} from '../services/api'

function averageBy(rows,key,bounds){
  return bounds.slice(0,-1).flatMap((low,index)=>{
    const high=bounds[index+1]
    const values=rows.filter(row=>row[key]>=low&&(row[key]<high||(index===bounds.length-2&&row[key]===high)))
    return values.length?[{label:low+'–'+high,value:Number(format(values.reduce((s,row)=>s+row.score,0)/values.length,2))}]:[]
  })
}
export default function Dashboard(){
  const filters=useFilters()
  const request=useQuery(()=>get('/analytics',filters.query),[JSON.stringify(filters.query)])
  const items=request.data?.records||[]
  const stats=request.data?.kpis||{}
  const cards=[
    ['Students analysed',stats.students,Users],['Total predictions',stats.predictions,Activity],
    ['Avg. predicted score',format(stats.average_score),Target],['Avg. attendance',stats.average_attendance==null?'—':format(stats.average_attendance)+'%',CalendarCheck],
    ['Avg. study / week',stats.average_study==null?'—':format(stats.average_study)+' h',Clock],['Avg. previous score',format(stats.average_previous),BookOpen],
    ['Below passing threshold',stats.below,GraduationCap],['Avg. change vs previous',format(stats.average_change),ChartNoAxesCombined],
  ]
  const points=items.map(r=>({...r.profile,score:r.score}))
  const days=[...new Set(items.map(r=>r.timestamp.slice(0,10)))].sort()
  const trend=days.map(label=>{const matches=items.filter(r=>r.timestamp.startsWith(label));return {label,value:Number(format(matches.reduce((s,r)=>s+r.score,0)/matches.length,2))}})
  return <><div className="heading section-head"><div><h1>Academic analytics</h1><p>Explore predicted exam scores and saved academic profiles.</p></div><Link className="button" to="/predict">New prediction <ArrowRight size={17}/></Link></div>
    <Filters {...filters} refresh={request.refresh} items={items}/><Feedback {...request}/>
    <div className="stat-grid">{cards.map(([label,value,Icon])=><section className="card stat" key={label}><span><Icon size={16}/>{label}</span><strong>{value??'—'}</strong></section>)}</div>
    {request.data&&<p className="muted update">Passing threshold {stats.pass_mark} / 100 · Updated {new Date(request.data.updated_at).toLocaleString()}</p>}
    {items.length===0?<section className="card empty"><ChartNoAxesCombined size={24}/><h3>No matching predictions</h3><p>Run a prediction in the local workspace to build your dashboard.</p><Link className="outline" to="/predict">Predict a score</Link></section>:
      <><div className="chart-grid"><Bars title="Predicted score distribution" data={distribution(points.map(p=>p.score))}/>
        <Bars title="Performance categories" data={categories.map(label=>({label,value:items.filter(r=>r.category===label).length}))}/>
        {[['Attendance','Attendance (%)'],['Hours_Studied','Study (hours/week)'],['Previous_Scores','Previous score']].map(([x,xLabel])=><Points key={x} title={xLabel+' vs predicted score'} data={points} x={x} y="score" xLabel={xLabel} yLabel="Predicted score"/>)}
        <Trend data={trend}/><Bars title="Average score by attendance range" data={averageBy(points,'Attendance',[0,60,75,90,100])}/>
        <Bars title="Average score by weekly study range" data={averageBy(points,'Hours_Studied',[0,10,20,30,100])}/></div>
        <Records items={items.slice(0,8)} title="Recent predictions"/></>}
  </>
}

