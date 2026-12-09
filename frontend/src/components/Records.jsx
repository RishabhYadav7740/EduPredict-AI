import {useState} from 'react'
import {Download, RefreshCcw, Search} from 'lucide-react'
import {categories,exportRows,format} from '../services/api'
import {Result} from './Profile'

const initial={search:'',category:'',start:'',end:'',min_attendance:0,max_attendance:100}
export function useFilters() {
  const [filters,setFilters]=useState(initial)
  const [page,setPage]=useState(1)
  const update=next=>{setFilters(next);setPage(1)}
  const query=Object.fromEntries(Object.entries(filters).filter(([,value])=>value!==''))
  return {filters,update,query,page,setPage}
}
export function Filters({filters,update,refresh,items}){
  const change=e=>update({...filters,[e.target.name]:e.target.value})
  return <form className="card filter" onSubmit={e=>{e.preventDefault();refresh()}}>
    <label className="search"><Search size={16}/><input aria-label="Search student ID" name="search" placeholder="Search student ID" value={filters.search} onChange={change}/></label>
    <label>Category<select name="category" value={filters.category} onChange={change}><option value="">All categories</option>{categories.map(c=><option key={c}>{c}</option>)}</select></label>
    <label>From<input type="date" name="start" value={filters.start} onChange={change}/></label>
    <label>To<input type="date" name="end" value={filters.end} onChange={change}/></label>
    <label>Attendance min<input type="number" name="min_attendance" min="0" max="100" value={filters.min_attendance} onChange={change}/></label>
    <label>Attendance max<input type="number" name="max_attendance" min="0" max="100" value={filters.max_attendance} onChange={change}/></label>
    <button type="submit" className="outline" aria-label="Refresh"><RefreshCcw size={16}/></button>
    <button type="button" className="outline" disabled={!items.length} onClick={()=>exportRows(items)}><Download size={16}/> CSV</button>
  </form>
}
export function Records({items,title='Prediction records'}){
  const [selected,setSelected]=useState(null)
  return <section className="card"><h3>{title}</h3>{items.length===0?<p className="muted">No predictions match these filters.</p>:
    <div className="table-wrap"><table><thead><tr>{['Student','Previous','Attendance','Study / week','Predicted','Category','Date','Details'].map(name=><th key={name}>{name}</th>)}</tr></thead>
    <tbody>{items.map(item=><tr key={item.id}><td>{item.student_id?.slice(0,8)||'Unstored'} {item.demo&&<span className="demo-tag">Sample</span>}</td>
      <td>{format(item.profile.Previous_Scores)}</td><td>{format(item.profile.Attendance)}%</td><td>{format(item.profile.Hours_Studied)} h</td>
      <td><strong>{format(item.score)}</strong></td><td><span className="pill">{item.category}</span></td>
      <td>{new Date(item.timestamp).toLocaleDateString()}</td><td><button className="outline" onClick={()=>setSelected(item)}>View</button></td></tr>)}</tbody></table></div>}
      {selected&&<div className="detail"><button className="outline" onClick={()=>setSelected(null)}>Close details</button><Result result={selected}/></div>}
  </section>
}

