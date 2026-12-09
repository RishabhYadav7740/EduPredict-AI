import {useState} from 'react'
import {Advice,Fields,Result,samples} from '../components/Profile'
import {Feedback,useQuery,useRequest} from '../components/Async'
import {format,get,post} from '../services/api'

export default function ImprovementPlan(){
  const fields=useQuery(()=>get('/model/features'),[])
  const history=useQuery(()=>get('/predictions',{size:100}),[])
  const request=useRequest()
  const [profile,setProfile]=useState({})
  const [prediction,setPrediction]=useState('')
  const [target,setTarget]=useState(75)
  const features=fields.data||[]
  const savedPredictions=history.data?.items||[]
  const result=request.data
  return <><div className="heading"><h1>Personalized improvement plan</h1><p>Build a weekly routine around your academic profile and explore a modeled target score.</p></div>
    <Feedback {...fields}/><Feedback {...history}/>
    <div className="split"><form className="card" onSubmit={e=>{e.preventDefault();request.run(()=>post('/recommendations',prediction?{prediction_id:prediction,target}:{profile,target}))}}>
      <h2>Plan inputs</h2><label>Saved prediction<select value={prediction} onChange={e=>{setPrediction(e.target.value);request.clear()}}>
        <option value="">Enter a profile</option>
        {savedPredictions.length>0&&<optgroup label="Student ID · Predicted marks">
          {savedPredictions.map(row=><option value={row.id} key={row.id}>{row.student_number} · {format(row.score)}</option>)}
        </optgroup>}
      </select></label>
      {!prediction&&<><button className="outline inline-space" type="button" onClick={()=>setProfile(samples(features))}>Use sample profile</button>
      <Fields features={features} profile={profile} setProfile={setProfile} prefix="plan"/></>}
      <label className="target">Target score<input type="number" required min="0" max="100" step="any" value={target} onChange={e=>setTarget(e.target.value)}/></label>
      <div className="actions"><button disabled={!features.length||request.loading}>Generate plan</button></div><Feedback {...request}/>
    </form>{result&&<div className="result-stack"><Result result={result.current} compact/><Advice items={result.current.recommendations}/>
      <section className="card"><h3>Modeled scenario</h3><p>{format(result.modeled_score)} points · Target {format(result.target)} · {result.reaches_target?'Target reached in scenario':'Below target in scenario'}</p>
      <ul className="compact-list">{features.filter(f=>result.scenario[f.key]!==result.current.profile[f.key]).map(f=><li key={f.key}>{f.label}: {result.current.profile[f.key]} → {result.scenario[f.key]} {f.unit}</li>)}</ul>
      <p className="muted">The scenario estimates model behavior. Actual results can differ.</p></section>
      <section className="card"><h3>Weekly routine</h3><ul className="compact-list">{result.routine.map(item=><li key={item}>{item}</li>)}</ul></section></div>}</div></>
}
