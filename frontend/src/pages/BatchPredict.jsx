import {useState} from 'react'
import {Download,UploadCloud} from 'lucide-react'
import {Feedback,useRequest} from '../components/Async'
import {Bars} from '../components/Charts'
import {Records} from '../components/Records'
import {categories,exportRows,format,post,sampleFile} from '../services/api'

export default function BatchPredict(){
  const [file,setFile]=useState(null)
  const request=useRequest(), sample=useRequest()
  const results=request.data||[]
  const choose=next=>{setFile(next);request.clear()}
  const upload=e=>{
    e.preventDefault()
    const body=new FormData()
    body.append('file',file)
    request.run(()=>post('/predict/batch',body))
  }
  return <><div className="heading"><h1>Batch prediction</h1><p>Run the trained model on up to 100 academic profiles in one CSV.</p></div>
    <form className="card" onSubmit={upload}>
      <label className="dropzone" onDragOver={e=>e.preventDefault()} onDrop={e=>{e.preventDefault();choose(e.dataTransfer.files[0])}}>
        <UploadCloud size={28}/><strong>{file?.name||'Drop a CSV here or choose a file'}</strong><small>UTF-8 CSV · maximum 500 KiB</small>
        <input type="file" accept=".csv,text/csv" onChange={e=>choose(e.target.files[0])}/>
      </label><div className="actions"><button disabled={!file||request.loading}>Run batch prediction</button>
        <button type="button" className="outline" onClick={()=>sample.run(sampleFile)}><Download size={16}/> Sample CSV</button>
        {results.length>0&&<button type="button" className="outline" onClick={()=>exportRows(results)}><Download size={16}/> Export results</button>}</div>
      <Feedback {...request}/><Feedback {...sample}/>
    </form>{results.length>0&&<><div className="stat-grid">
      {[['Predictions',results.length],['Average predicted score',format(results.reduce((s,r)=>s+r.score,0)/results.length)],['Below passing threshold',results.filter(row=>row.category==='Below threshold').length]].map(([label,value])=><section className="card stat" key={label}><span>{label}</span><strong>{value}</strong></section>)}
      </div><Bars title="Performance categories" data={categories.map(label=>({label,value:results.filter(row=>row.category===label).length}))}/>
      <Records items={results} title="Batch results"/></>}</>
}

