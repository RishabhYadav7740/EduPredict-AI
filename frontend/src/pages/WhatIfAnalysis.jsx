import {useState} from 'react'
import {FlaskConical} from 'lucide-react'
import {Fields,Result,samples} from '../components/Profile'
import {Feedback,useQuery,useRequest} from '../components/Async'
import {Bars} from '../components/Charts'
import {format,get,post} from '../services/api'

export default function WhatIfAnalysis({publicDemo}){
  const fields=useQuery(()=>get('/model/features'),[])
  const request=useRequest()
  const [base,setBase]=useState({})
  const [option,setOption]=useState({})
  const [target,setTarget]=useState(75)
  const [demo,setDemo]=useState(false)
  const features=fields.data||[]
  const alternative={...option,Previous_Scores:base.Previous_Scores}
  const compare=save=>request.run(()=>post('/what-if',{baseline:base,alternative:save?request.data.alternative.profile:alternative,target,save,demo}))
  const result=request.data
  return <><div className="heading section-head"><div><h1>What-if analysis</h1><p>Compare two modeled profiles with the same previous score.</p></div>
    <button className="outline" disabled={!features.length} onClick={()=>{const profile=samples(features);setBase(profile);setOption({...profile,Attendance:94,Hours_Studied:24});setDemo(true);request.clear()}}>Load sample scenario</button></div>
    <Feedback {...fields}/><form onSubmit={e=>{e.preventDefault();compare(false)}}>
    <div className="split"><section className="card"><h2>Baseline profile</h2><Fields features={features} profile={base} setProfile={p=>{setBase(p);request.clear()}} prefix="baseline"/></section>
    <section className="card"><h2>Alternative profile</h2><Fields features={features} profile={alternative} setProfile={p=>{setOption(p);request.clear()}} prefix="alternative" lockPrevious sliders/></section></div>
    <div className="actions"><label className="target">Target score<input type="number" required min="0" max="100" step="any" value={target} onChange={e=>{setTarget(e.target.value);request.clear()}}/></label>
    <button disabled={!features.length||request.loading}><FlaskConical size={17}/> Compare scenarios</button></div></form><Feedback {...request}/>
    {result&&<><section className="card scenario-result"><div><h2>{result.delta>=0?'+':''}{format(result.delta,2)} modeled points</h2><p>{result.reaches_target?'Alternative reaches target':'Alternative is below target'} of {format(result.target)}.</p></div>
      {!publicDemo&&<button className="outline" disabled={result.saved||request.loading} onClick={()=>compare(true)}>{result.saved?'Scenario saved':'Save alternative'}</button>}</section>
      <div className="split"><Result result={result.baseline} compact/><Result result={result.alternative} compact/></div>
      <Bars title="Change in feature contributions" caption="Alternative contribution minus baseline contribution, in predicted score points."
        data={result.alternative.contributions.map(item=>({...item,value:Number((item.value-result.baseline.contributions.find(row=>row.key===item.key).value).toFixed(3))}))} horizontal/>
      <p className="muted">Scenario differences describe the model and cannot establish causal effects or guarantee exam outcomes.</p></>}
  </>
}

