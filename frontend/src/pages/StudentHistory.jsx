import {useState} from 'react'
import {api,get} from '../services/api'
import {Filters,Records,useFilters} from '../components/Records'
import {Feedback,useQuery,useRequest} from '../components/Async'

export default function StudentHistory({publicDemo}){
  const filters=useFilters()
  const [sort,setSort]=useState('newest')
  const request=useQuery(()=>get('/predictions',{...filters.query,page:filters.page,sort}),[JSON.stringify(filters.query),filters.page,sort])
  const exported=useQuery(()=>get('/analytics',filters.query),[JSON.stringify(filters.query)])
  const clear=useRequest()
  const [confirm,setConfirm]=useState(false)
  const total=request.data?.total||0
  return <><div className="heading"><h1>Student history</h1><p>Review anonymous academic profiles and their stored score estimates.</p></div>
    <Filters {...filters} refresh={()=>{request.refresh();exported.refresh()}} items={exported.data?.records||[]}/>
    <Feedback {...request}/><Feedback {...clear}/>
    <div className="section-head history-controls"><label>Sort <select value={sort} onChange={e=>{setSort(e.target.value);filters.setPage(1)}}>
      <option value="newest">Newest</option><option value="oldest">Oldest</option><option value="highest">Highest score</option><option value="lowest">Lowest score</option>
    </select></label>{!publicDemo&&<>{confirm?<div className="actions"><button className="outline" onClick={()=>setConfirm(false)}>Cancel</button><button onClick={()=>clear.run(async()=>{const r=await api.delete('/demo',{params:{confirm:'demo'}});setConfirm(false);request.refresh();exported.refresh();return r.data})}>Confirm clearing sample records</button></div>:
      <button className="outline" onClick={()=>setConfirm(true)}>Clear sample records</button>}</>}</div>
    {clear.data&&<p role="status">Removed {clear.data.removed} sample predictions.</p>}
    <Records items={request.data?.items||[]}/>
    <div className="actions"><button className="outline" disabled={filters.page===1} onClick={()=>filters.setPage(filters.page-1)}>Previous</button>
    <span>Page {filters.page} of {Math.max(1,Math.ceil(total/15))} · {total} records</span>
    <button className="outline" disabled={filters.page*15>=total} onClick={()=>filters.setPage(filters.page+1)}>Next</button></div></>
}

