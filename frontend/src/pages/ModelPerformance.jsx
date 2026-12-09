import {Bars,Points,distribution} from '../components/Charts'
import {Feedback,useQuery} from '../components/Async'
import {format,get} from '../services/api'

export default function ModelPerformance(){
  const metrics=useQuery(()=>get('/model/metrics'),[])
  const info=useQuery(()=>get('/model/info'),[])
  const m=metrics.data,i=info.data
  const measures=m?[['MAE',m.mae],['RMSE',m.rmse],['MSE',m.mse],['R²',m.r2],['Median absolute error',m.median_ae],['Cross-validation MAE',m.cv_mae],['Batch latency · ms per row',m.latency_ms_per_row],['90% interval coverage',m.interval.coverage*100,'%']]:[]
  return <><div className="heading"><h1>Model performance</h1><p>Review reproducible training results and untouched test-set evaluation.</p></div>
    <Feedback {...metrics}/><Feedback {...info}/>
    {i&&<section className="card model-summary"><div><h2>{i.model}</h2><p>{i.records.toLocaleString()} cleaned rows · {i.features} inputs · Version {i.version}</p><span className="muted">Trained {new Date(i.trained_at).toLocaleString()}</span></div><a className="outline" href={i.source} target="_blank" rel="noreferrer">Dataset source</a></section>}
    {m&&<><div className="stat-grid">{measures.map(([label,value,suffix])=><section className="card stat" key={label}><span>{label}</span><strong>{format(value,label.includes('latency')?4:3)}{suffix||''}</strong></section>)}</div>
    <div className="chart-grid"><Points title="Actual vs predicted" data={m.points} x="actual" y="predicted" xLabel="Dataset exam score" yLabel="Predicted score"/>
    <Bars title="Residual distribution" data={distribution(m.points.map(p=>p.residual),Array.from({length:12},(_,n)=>n*4+Math.floor(Math.min(...m.points.map(p=>p.residual))/4)*4).concat([Math.ceil(Math.max(...m.points.map(p=>p.residual))) ]).sort((a,b)=>a-b).filter((v,n,a)=>n===0||v!==a[n-1]))}/>
    <Points title="Residual vs predicted" data={m.points} x="predicted" y="residual" xLabel="Predicted score" yLabel="Actual minus predicted"/>
    <Bars title="Test MAE by model" horizontal data={m.comparison.map(row=>({label:row.model,value:Number(format(row.mae,3))}))}/>
    <Bars title="Test RMSE by model" horizontal data={m.comparison.map(row=>({label:row.model,value:Number(format(row.rmse,3))}))}/>
    <Bars title="Test R² by model" horizontal data={m.comparison.map(row=>({label:row.model,value:Number(format(row.r2,3))}))}/>
    <Bars title="Permutation importance" horizontal data={m.importance.map(row=>({label:row.feature.replaceAll('_',' '),value:row.value}))}/>
    <Bars title="Test MAE by attendance band" caption={m.attendance_error.map(row=>row.band+' · n='+row.count).join(' / ')} data={m.attendance_error.map(row=>({label:row.band,value:row.mae}))}/></div>
    <section className="card"><h3>Prediction interval evaluation</h3><p>{m.interval.calibration_rows} calibration rows · {m.interval.test_rows} test rows · Unclipped half-width {format(m.interval.radius,2)} points.</p></section></>}
    {i&&<section className="card"><h3>Known limitations</h3><ul className="compact-list">{i.limitations.map(item=><li key={item}>{item}</li>)}</ul></section>}</>
}

