import {useEffect,useId,useRef,useState} from 'react'
import {ChevronDown} from 'lucide-react'
import {format} from '../services/api'

export default function SavedPredictionPicker({predictions,value,onChange}){
  const id=useId()
  const trigger=useRef(null)
  const list=useRef(null)
  const [open,setOpen]=useState(false)
  const selected=predictions.find(row=>row.id===value)

  useEffect(()=>{
    if(open) {
      const selectedOption=list.current?.querySelector('[aria-selected="true"]')
      const option=selectedOption || list.current?.firstElementChild
      option?.focus()
    }
  },[open])

  function choose(predictionId){
    onChange(predictionId)
    trigger.current?.focus()
    setOpen(false)
  }

  function handleKeys(event){
    const {key,target,currentTarget}=event
    if(key==='Escape'){
      event.preventDefault()
      trigger.current?.focus()
      setOpen(false)
    }else if(key==='Enter'||key===' '){
      event.preventDefault()
      choose(target.dataset.predictionId)
    }else if(['ArrowDown','ArrowUp','Home','End'].includes(key)){
      event.preventDefault()
      const next={
        ArrowDown:target.nextElementSibling,
        ArrowUp:target.previousElementSibling,
        Home:currentTarget.firstElementChild,
        End:currentTarget.lastElementChild,
      }
      next[key]?.focus()
    }
  }

  return <div className="saved-picker" onBlur={event=>{
    if(!event.currentTarget.contains(event.relatedTarget)) setOpen(false)
  }}>
    <span className="saved-picker-label" id={id+'-label'}>Saved prediction</span>
    <button ref={trigger} type="button" className="outline saved-picker-trigger"
      aria-labelledby={id+'-label '+id+'-value'} aria-haspopup="listbox" aria-expanded={open}
      aria-controls={open?id+'-options':undefined} onClick={()=>setOpen(!open)}
      onKeyDown={event=>{
        if(event.key==='ArrowDown'||event.key==='ArrowUp'){
          event.preventDefault()
          setOpen(true)
        }
      }}>
      <span id={id+'-value'}>{selected?'Student '+selected.student_number:'Enter a profile'}</span>
      {selected&&<span className="saved-picker-marks">{format(selected.score)} marks</span>}
      <ChevronDown aria-hidden="true" size={16}/>
    </button>
    {open&&<div className="saved-picker-panel">
      <div className="saved-picker-columns saved-picker-heading" aria-hidden="true" onMouseDown={event=>event.preventDefault()}>
        <span>Student ID</span><span>Predicted marks</span>
      </div>
      <ul ref={list} id={id+'-options'} role="listbox" aria-labelledby={id+'-label'} onKeyDown={handleKeys}>
        <li role="option" tabIndex={-1} aria-selected={value===''} data-prediction-id=""
          className="saved-picker-option" onClick={()=>choose('')}>Enter a profile</li>
        {predictions.map(row=><li key={row.id} role="option" tabIndex={-1}
          aria-selected={row.id===value} data-prediction-id={row.id}
          aria-label={'Student '+row.student_number+', '+format(row.score)+' predicted marks'}
          className="saved-picker-columns saved-picker-option" onClick={()=>choose(row.id)}>
          <span>{row.student_number}</span><span>{format(row.score)}</span>
        </li>)}
      </ul>
    </div>}
  </div>
}
