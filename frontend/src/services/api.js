import axios from 'axios'
export const api = axios.create({baseURL:import.meta.env.VITE_API_URL || '/api',timeout:60000})
export const get = async (path,params) => (await api.get(path,{params})).data
export const post = async (path,body) => (await api.post(path,body)).data
export const errorText = error => {
  const detail = error.response?.data?.detail
  return Array.isArray(detail) ? detail.map(item=>item.loc.slice(1).join('.') + ' — ' + item.msg).join(' / ') : detail || error.message
}
export const format = (value,digits=1) => value == null ? '—' : Number(value).toFixed(digits)
export const categories = ['Below threshold','Developing','Satisfactory','Strong','Excellent']
export async function sampleFile() {
  const {data} = await api.get('/sample',{responseType:'blob'})
  download(data,'sample_students.csv')
}
export function download(blob,name) {
  const url = URL.createObjectURL(blob)
  const anchor = document.createElement('a')
  anchor.href=url
  anchor.download=name
  anchor.click()
  setTimeout(()=>URL.revokeObjectURL(url),1000)
}
export function exportRows(items) {
  const columns=['id','student_id','score','category','demo',...Object.keys(items[0]?.profile || {})]
  const quote=value=>'"'+String(value??'').replaceAll('"','""')+'"'
  const csv=[columns.join(','),...items.map(row=>columns.map(key=>quote(key==='student_id' ? row.student_number : row[key] ?? row.profile[key])).join(','))]
  download(new Blob([csv.join('\n')],{type:'text/csv'}),'edupredict_results.csv')
}
