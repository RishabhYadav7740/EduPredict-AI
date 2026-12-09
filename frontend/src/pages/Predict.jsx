import {useState} from 'react'
import {Sparkles} from 'lucide-react'
import {Fields,Result,samples} from '../components/Profile'
import {Feedback,useQuery,useRequest} from '../components/Async'
import {get,post} from '../services/api'

export default function Predict(){
  const fields=useQuery(()=>get('/model/features'),[])
  const request=useRequest()
  const [profile,setProfile]=useState({})
  const [demo,setDemo]=useState(false)
  const features=fields.data||[]
  return <><div className="heading"><h1>Student score prediction</h1><p>Enter academic indicators to estimate an exam score and review the contributing factors.</p></div>
    <Feedback {...fields}/><div className="split"><form className="card" onSubmit={e=>{e.preventDefault();request.run(()=>post('/predict',{profile,demo}))}}>
    <div className="section-head"><h2>Student profile</h2><button className="outline" type="button" disabled={!features.length} onClick={()=>{setProfile(samples(features));setDemo(true);request.clear()}}>Use sample profile</button></div>
    <Fields features={features} profile={profile} setProfile={setProfile}/>
    <div className="actions"><button disabled={request.loading||!features.length}><Sparkles size={17}/> Predict score</button>
    <button type="button" className="outline" onClick={()=>{setProfile({});setDemo(false);request.clear()}}>Reset</button></div><Feedback {...request}/></form>
    {request.data?<Result result={request.data}/>:<section className="card empty"><Sparkles size={24}/><h3>Prediction results</h3><p>Your score estimate, interval and feature contributions will appear here.</p></section>}</div></>
}

