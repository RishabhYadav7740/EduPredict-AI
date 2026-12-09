import {useState} from 'react'
import {Points} from './Charts'
import {format} from '../services/api'

const pageSize=15

export default function ScoreComparison({training,test}){
  const [split,setSplit]=useState('test')
  const [page,setPage]=useState(0)
  const isTraining=split==='training'
  const rows=isTraining?training:test
  const offset=page*pageSize
  const pageCount=Math.max(1,Math.ceil(rows.length/pageSize))
  return <section className="card score-comparison" aria-labelledby="score-comparison-title">
    <div className="section-head">
      <h2 id="score-comparison-title">Actual vs predicted scores</h2>
      <label>Dataset split
        <select value={split} onChange={event=>{setSplit(event.target.value);setPage(0)}}>
          <option value="test">Test set</option>
          <option value="training">Training set</option>
        </select>
      </label>
    </div>
    <Points title={isTraining?'Training set':'Test set'} data={rows} x="actual" y="predicted"
      xLabel="Actual exam score" yLabel="Predicted exam score" agreement
      caption={isTraining
        ? 'The model was fitted on these records. The diagonal marks exact matches.'
        : 'These records were held out until evaluation. The diagonal marks exact matches.'}/>
    <div className="table-wrap">
      <table aria-label="Actual and predicted scores">
        <thead><tr><th scope="col">Row</th><th scope="col">Actual score</th><th scope="col">Predicted score</th><th scope="col">Actual minus predicted</th></tr></thead>
        <tbody>{rows.slice(offset,offset+pageSize).map((row,index)=><tr key={offset+index+1}>
          <th scope="row">{offset+index+1}</th><td>{format(row.actual,2)}</td>
          <td>{format(row.predicted,2)}</td><td>{format(row.residual,2)}</td>
        </tr>)}</tbody>
      </table>
    </div>
    <div className="actions">
      <button type="button" className="outline" disabled={page===0} onClick={()=>setPage(page-1)}>Previous rows</button>
      <span className="muted">{rows.length.toLocaleString()} records · Page {page+1} of {pageCount}</span>
      <button type="button" className="outline" disabled={page>=pageCount-1} onClick={()=>setPage(page+1)}>Next rows</button>
    </div>
  </section>
}
