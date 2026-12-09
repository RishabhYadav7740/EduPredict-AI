import {Bars} from './Charts'
import {format} from '../services/api'

export const samples=features=>Object.fromEntries(features.map(field=>[field.key,field.sample]))
export function Fields({features,profile,setProfile,prefix='profile',lockPrevious=false,sliders=false}){
  return <div className="fields">{features.map(field=>{
    const key=field.key, id=prefix+'-'+key, value=profile[key]??''
    const disabled=lockPrevious && key==='Previous_Scores'
    const update=e=>setProfile({...profile,[key]:field.options?e.target.value:e.target.value===''?'':Number(e.target.value)})
    return <div className="field" key={key}><label htmlFor={id}>{field.label}{!field.options && <small>{field.unit}</small>}</label>
      {field.options ? <select id={id} value={value} onChange={update} required><option value="">Select an option</option>{field.options.map(option=><option key={option}>{option}</option>)}</select> :
        <><input id={id} type="number" min={field.min} max={field.max} step={key==='Tutoring_Sessions'?1:'any'} required value={value} disabled={disabled} onChange={update}/>
        {sliders&&!disabled&&<input type="range" aria-label={field.label+' slider'} min={field.training_min} max={field.training_max}
          step={key==='Tutoring_Sessions'?1:.5} value={value==='' ? field.sample : value} onChange={update}/>}</>}
    </div>
  })}</div>
}
export function Result({result,compact=false}){
  const change=result.score-result.profile.Previous_Scores
  return <div className="result-stack"><section className="card result-card">
    <div className="gauge" role="meter" aria-label="Predicted score" aria-valuenow={result.score} aria-valuemin={0} aria-valuemax={100} style={{'--score':result.score+'%'}}>
      <div><strong>{format(result.score)}</strong><small>out of 100</small></div>
    </div>
    <div><span className="pill">{result.category}</span>{result.demo&&<span className="demo-tag">Sample</span>}
      <h3>Predicted exam score</h3><p>{change>=0?'+':''}{format(change)} points versus previous score</p>
      <p className="muted">90% interval · {format(result.interval[0])} to {format(result.interval[1])}</p>
      {!compact&&<small className="muted">{new Date(result.timestamp).toLocaleString()}</small>}</div>
  </section>
  {result.warnings.map(warning=><p className="feedback error" key={warning}>{warning}</p>)}
  {!compact&&<><Bars title="Feature contributions" caption={'Shapley point changes from a background prediction of '+format(result.baseline)+' points.'}
    data={result.contributions} horizontal/><Advice items={result.recommendations}/></>}
  </div>
}
export function Advice({items}){
  return <section className="card"><h3>Suggested actions</h3><ul className="advice">{items.map(item=><li key={item.category}><strong>{item.category}</strong><p>{item.text}</p></li>)}</ul></section>
}

