export function localClock(now,timezone){const p=Object.fromEntries(new Intl.DateTimeFormat("en-GB",{timeZone:timezone,year:"numeric",month:"2-digit",day:"2-digit",hour:"2-digit",minute:"2-digit",hourCycle:"h23"}).formatToParts(now).map(x=>[x.type,x.value]));return {date:p.year+"-"+p.month+"-"+p.day,time:p.hour+":"+p.minute};}
export function taskPublishedToday(rows,taskId,date){
 return rows.filter(x=>{
  if(x.task_id!==taskId||!["success","partial"].includes(x.status))return false;
  try{return localClock(new Date(String(x.started_at).replace(" ","T")+"Z"),"Asia/Shanghai").date===date}catch{return false;}
 }).reduce((sum,x)=>sum+Math.max(0,Number(x.published_count||0)),0);
}
export function dailyRemaining(globalLimit,globalPublished,taskLimit,taskPublished){
 return Math.max(0,Math.min(Number(globalLimit)-Number(globalPublished),Number(taskLimit)-Number(taskPublished)));
}
export function nextRunLabel(task,now,runs){
 try{
  const c=localClock(now,task.timezone);
  if(task.content_type==="blog")return "每5分钟检查（起始 "+task.schedule_time+"） ("+task.timezone+")"+(task.enabled?"":" · 已暂停");
  const ran=runs.some(r=>r.task_id===task.id&&r.scheduled_for===c.date);
  const next=(!ran&&c.time<task.schedule_time)?c.date:localClock(new Date(now.getTime()+36*60*60*1000),task.timezone).date;
  return next+" "+task.schedule_time+" ("+task.timezone+")"+(task.enabled?"":" · 已暂停");
 }catch{return "时区无效"}
}
