import {ArrowRight,ChartNoAxesCombined,FlaskConical,ScanLine} from 'lucide-react'
import {Link} from 'react-router-dom'
import {get,format} from '../services/api'
import {useQuery} from '../components/Async'

export default function Home(){
  const {data:info}=useQuery(()=>get('/model/info'),[])
  const {data:metrics}=useQuery(()=>get('/model/metrics'),[])
  const features=[
    [ScanLine,'Score prediction','Estimate a final exam score and see how each input contributed.','/predict'],
    [ChartNoAxesCombined,'Academic dashboard','Explore stored predictions, cohort trends and academic indicators.','/dashboard'],
    [FlaskConical,'What-if analysis','Compare a baseline profile with a different study, attendance or tutoring scenario.','/what-if'],
  ]
  return <><section className="hero"><div><p className="eyebrow">Academic analytics workspace</p><h1>EduPredict <em>AI</em></h1>
    <h2>Intelligent Student Performance Prediction and Academic Analytics</h2>
    <p>Explore expected exam scores from prior performance, attendance and study habits. See the model’s reasoning and compare practical scenarios.</p>
    <div className="actions"><Link className="button" to="/predict">Predict a score <ArrowRight size={17}/></Link><Link className="outline" to="/dashboard">Open dashboard</Link></div></div>
    <div className="hero-model"><ChartNoAxesCombined size={27}/><small>Selected regression model</small><strong>{info?.model||'Student score regression'}</strong>
      <div><span><b>{format(metrics?.mae,2)}</b><small>Test MAE · points</small></span><span><b>{info?.records?.toLocaleString()||'—'}</b><small>Dataset records</small></span></div>
      <Link to="/model">View evaluation <ArrowRight size={15}/></Link></div></section>
    <div className="home-grid">{features.map(([Icon,title,copy,path])=><Link className="card feature" key={path} to={path}><span><Icon size={22}/></span><h3>{title}</h3><p>{copy}</p><ArrowRight size={19}/></Link>)}</div>
    <section className="card home-flow"><h2>From profile to score</h2><p>Enter an academic profile. The trained regression pipeline prepares the inputs, estimates a score and calculates Shapley contributions. The local workspace stores anonymous predictions for review.</p>
      <p className="muted">React · FastAPI · scikit-learn · SQLite / PostgreSQL</p></section></>
}

