import {Bar,BarChart,CartesianGrid,Cell,ReferenceLine,ResponsiveContainer,Scatter,ScatterChart,Tooltip,XAxis,YAxis} from 'recharts'
const colors=['#6366f1','#2c9bd7','#9b65df','#19a895','#ef9c52']
const grid=<CartesianGrid strokeDasharray="3 5" stroke="var(--line)"/>
export function Graph({title,caption,children}){
  return <section className="card chart"><h3>{title}</h3>{caption&&<p className="muted">{caption}</p>}
    <div className="chart-area"><ResponsiveContainer width="100%" height="100%">{children}</ResponsiveContainer></div></section>
}
export function Bars({title,caption,data,x='label',y='value',horizontal=false}){
  return <Graph title={title} caption={caption}><BarChart data={data} layout={horizontal?'vertical':'horizontal'} margin={{left:horizontal?12:0,right:14}}>
    {grid}{horizontal?<><XAxis type="number"/><YAxis type="category" dataKey={x} width={125} tick={{fontSize:11}}/></>:<><XAxis dataKey={x} tick={{fontSize:11}}/><YAxis width={42}/></>}
    <Tooltip cursor={{fill:'var(--soft)'}}/><ReferenceLine {...(horizontal?{x:0}:{y:0})} stroke="var(--line)"/>
    <Bar dataKey={y} radius={[4,4,2,2]}>{data.map((item,i)=><Cell key={i} fill={item[y]<0?'#e28b73':horizontal?'#6366f1':colors[i%colors.length]}/>)}</Bar>
  </BarChart></Graph>
}
export function Points({title,caption,data,x,y,xLabel,yLabel,agreement=false}){
  const domain=agreement?[0,100]:undefined
  return <Graph title={title} caption={caption}><ScatterChart margin={{bottom:16,right:18}}>
    {grid}<XAxis dataKey={x} type="number" domain={domain} name={xLabel} label={{value:xLabel,position:'insideBottom',offset:-12}}/>
    <YAxis width={55} dataKey={y} type="number" domain={domain} name={yLabel}/><Tooltip cursor={{strokeDasharray:'3 3'}}/>
    {agreement&&<ReferenceLine segment={[{x:0,y:0},{x:100,y:100}]} stroke="var(--muted)" strokeDasharray="4 4"/>}
    <Scatter data={data} fill="#6366f1" fillOpacity={.52} isAnimationActive={!agreement}/>
  </ScatterChart></Graph>
}
export function distribution(values,bounds=[0,50,60,70,80,90,100]){
  return bounds.slice(0,-1).map((low,index)=>{
    const high=bounds[index+1]
    return {label:low+'–'+high,value:values.filter(v=>v>=low && (v<high || (index===bounds.length-2 && v===high))).length}
  })
}

