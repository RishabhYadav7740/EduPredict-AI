import {useCallback,useEffect,useRef,useState} from 'react'
import {AlertCircle, LoaderCircle} from 'lucide-react'
import {errorText} from '../services/api'

export function useRequest(){
  const [state,setState]=useState({loading:false,data:null,error:''})
  const latest=useRef(0)
  const run=useCallback(async action=>{
    const id=++latest.current
    setState(previous=>({...previous,loading:true,error:''}))
    try {
      const data=await action()
      if(id===latest.current) setState({loading:false,data,error:''})
      return data
    } catch(error) {
      if(id===latest.current) setState(previous=>({...previous,loading:false,error:errorText(error)}))
    }
  },[])
  const clear=useCallback(()=>{latest.current++;setState({loading:false,data:null,error:''})},[])
  return {...state,run,clear}
}

export function useQuery(action,deps) {
  const request=useRequest()
  useEffect(()=>{request.run(action)},[request.run,...deps])
  return {...request,refresh:()=>request.run(action)}
}

export function Feedback({loading,error}){
  return <>{loading && <p className="feedback" role="status"><LoaderCircle size={16} className="spin"/> Loading…</p>}
    {error && <p className="feedback error" role="alert"><AlertCircle size={17}/>{error}</p>}</>
}

