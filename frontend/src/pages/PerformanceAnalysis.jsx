import {Bars,Points,distribution} from '../components/Charts'
import {Feedback,useQuery} from '../components/Async'
import {get} from '../services/api'

export default function PerformanceAnalysis(){
  const observed=useQuery(()=>get('/analytics/observations'),[])
  const metrics=useQuery(()=>get('/model/metrics'),[])
  const columns=[['Attendance','Attendance (%)'],['Hours_Studied','Weekly study (hours)'],['Previous_Scores','Previous score'],['Sleep_Hours','Nightly sleep (hours)'],['Tutoring_Sessions','Monthly tutoring sessions']]
  return <><div className="heading"><h1>Performance analysis</h1><p>Explore a fixed sample of 500 historical dataset rows and review held-out feature importance.</p></div>
    <Feedback {...observed}/><Feedback {...metrics}/>
    <div className="card"><h2>About these observations</h2><p>The dataset associates academic habits with recorded exam scores. Its sampling and collection process are undocumented. Relationships can reflect other factors and do not establish cause and effect.</p></div>
    <div className="chart-grid">{observed.data&&<>{columns.map(([x,label])=><Points key={x} title={label+' and exam score'} data={observed.data} x={x} y="Exam_Score" xLabel={label} yLabel="Dataset exam score"/>)}
    <Bars title="Historical exam score distribution" data={distribution(observed.data.map(row=>row.Exam_Score))}/></>}
    {metrics.data&&<Bars title="Global feature importance" caption="Increase in held-out MAE after shuffling each feature." data={metrics.data.importance.map(item=>({label:item.feature.replaceAll('_',' '),value:item.value}))} horizontal/>}</div></>
}

