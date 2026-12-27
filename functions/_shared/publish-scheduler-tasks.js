import {ensurePublishScheduler} from "./publish-scheduler-schema.js";
import {ensureBlogSchema} from "./blog-cms-records.js";
import {localClock,taskPublishedToday,nextRunLabel} from "./publish-scheduler-policy.js";

export async function getPublishTasks(db){
 await ensurePublishScheduler(db);
 const tasks=(await db.prepare("SELECT * FROM xuyi_publish_tasks ORDER BY content_type,name,id").all()).results||[];
 const runs=(await db.prepare("SELECT * FROM xuyi_publish_runs ORDER BY started_at DESC LIMIT 100").all()).results||[];
 const now=new Date();
 return {tasks:tasks.map(t=>({...t,enabled:Boolean(t.enabled),nextRun:nextRunLabel(t,now,runs)})),runs};
}
export async function savePublishTask(db,input){
 await ensurePublishScheduler(db);
 const id=String(input?.id||"").trim()||("task-"+crypto.randomUUID());
 if(!/^[a-z0-9][a-z0-9-]{2,70}$/.test(id))throw Error("任务 ID 格式无效");
 const type=String(input?.content_type||"");if(!["reviews","blog"].includes(type))throw Error("任务类型只能是产品评价或 Blog");
 const name=String(input?.name||"").trim().slice(0,100);if(name.length<2)throw Error("请填写任务名称");
 const timezone=String(input?.timezone||"Asia/Shanghai");try{new Intl.DateTimeFormat("en-US",{timeZone:timezone}).format(new Date())}catch{throw Error("时区无效")}
 if(type==="reviews"&&timezone!=="Asia/Shanghai")throw Error("产品评价日期和每日发布上限按北京时间统计，评价任务时区固定为 Asia/Shanghai");
 const time=String(input?.schedule_time||"");if(!/^([01]\d|2[0-3]):[0-5]\d$/.test(time))throw Error("执行时间必须为 HH:mm");
 const limit=Number(input?.daily_limit),max=type==="reviews"?20:10;if(!Number.isInteger(limit)||limit<1||limit>max)throw Error("每日数量超出允许范围 1–"+max);
 const existing=await db.prepare("SELECT content_type FROM xuyi_publish_tasks WHERE id=?").bind(id).first();
 if(["reviews-daily","blog-daily"].includes(id)&&existing&&existing.content_type!==type)throw Error("系统默认任务类型不能更改");
 const enabled=input?.enabled===false||input?.enabled===0?0:1;
 if(enabled){const active=(await db.prepare("SELECT id,daily_limit FROM xuyi_publish_tasks WHERE content_type=? AND enabled=1 AND id<>?").bind(type,id).all()).results||[];const total=active.reduce((sum,x)=>sum+Number(x.daily_limit||0),0);if(total+limit>max)throw Error("同类型所有启用任务的每日总上限不能超过 "+max+" 条");}
 await db.prepare("INSERT INTO xuyi_publish_tasks(id,content_type,name,enabled,timezone,schedule_time,daily_limit) VALUES(?,?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET content_type=excluded.content_type,name=excluded.name,enabled=excluded.enabled,timezone=excluded.timezone,schedule_time=excluded.schedule_time,daily_limit=excluded.daily_limit,updated_at=CURRENT_TIMESTAMP").bind(id,type,name,enabled,timezone,time,limit).run();
 return {id};
}
export async function mutatePublishTask(db,action,id){
 await ensurePublishScheduler(db);const key=String(id||"");if(!/^[a-z0-9][a-z0-9-]{2,70}$/.test(key))throw Error("任务 ID 无效");
 if(action==="delete"){if(["reviews-daily","blog-daily"].includes(key))throw Error("系统默认任务不能删除，可以暂停");await db.prepare("DELETE FROM xuyi_publish_tasks WHERE id=?").bind(key).run();return {deleted:true};}
 if(action==="pause"||action==="resume"){
  const task=await db.prepare("SELECT content_type,daily_limit FROM xuyi_publish_tasks WHERE id=?").bind(key).first();if(!task)throw Error("任务不存在");
  const enabled=action==="resume"?1:0;
  if(enabled){const max=task.content_type==="reviews"?20:10;const active=(await db.prepare("SELECT daily_limit FROM xuyi_publish_tasks WHERE content_type=? AND enabled=1 AND id<>?").bind(task.content_type,key).all()).results||[];const total=active.reduce((sum,x)=>sum+Number(x.daily_limit||0),0);if(total+Number(task.daily_limit||0)>max)throw Error("恢复后同类型每日总上限会超过 "+max+" 条");}
  const r=await db.prepare("UPDATE xuyi_publish_tasks SET enabled=?,updated_at=CURRENT_TIMESTAMP WHERE id=?").bind(enabled,key).run();if(!r.meta?.changes)throw Error("任务不存在");return {enabled:Boolean(enabled)};
 }
 throw Error("未知任务操作");
}
export async function claimDuePublishTasks(db,now=new Date()){
 await ensurePublishScheduler(db);
 const tasks=(await db.prepare("SELECT * FROM xuyi_publish_tasks WHERE enabled=1 ORDER BY content_type,schedule_time").all()).results||[];
 const claimed=[];
 const blogTasks=tasks.filter(t=>t.content_type==="blog");
 let blogPublishedRows=[];
 if(blogTasks.length){
  await ensureBlogSchema(db);
  await db.prepare("UPDATE xuyi_blog_schedule SET status='cancelled',approved=0,updated_at=CURRENT_TIMESTAMP WHERE status='scheduled' AND EXISTS (SELECT 1 FROM xuyi_blog_posts WHERE slug=xuyi_blog_schedule.slug AND status IN ('published','retired'))").run();
  blogPublishedRows=(await db.prepare("SELECT published_at FROM xuyi_blog_schedule WHERE status='published' AND published_at IS NOT NULL").all()).results||[];
 }
 for(const task of tasks){
  let clock;try{clock=localClock(now,task.timezone)}catch{continue}
  let scheduledFor=clock.date;
  if(task.content_type==="reviews"&&task.created_at){try{const created=localClock(new Date(String(task.created_at).replace(" ","T")+"Z"),task.timezone);if(created.date===clock.date&&created.time>=task.schedule_time)continue;}catch{}}
  if(task.content_type==="reviews"){
   if(clock.time<task.schedule_time)continue;
  }else{
   if(clock.time<task.schedule_time)continue;
   const due=await db.prepare("SELECT COUNT(*) AS n FROM xuyi_blog_schedule WHERE status='scheduled' AND approved=1 AND scheduled_at<=?").bind(now.toISOString()).first();
   if(Number(due?.n||0)<1)continue;
   const active=blogTasks.reduce((sum,t)=>sum+Number(t.daily_limit||0),0);
   const quotaDate=localClock(now,"Asia/Shanghai").date;
   const already=blogPublishedRows.filter(x=>{try{return localClock(new Date(x.published_at),"Asia/Shanghai").date===quotaDate}catch{return false}}).length;
   const taskRuns=(await db.prepare("SELECT task_id,started_at,published_count,status FROM xuyi_publish_runs WHERE task_id=? AND status IN ('success','partial')").bind(task.id).all()).results||[];
   const taskAlready=taskPublishedToday(taskRuns,task.id,quotaDate);
   if(already>=active||taskAlready>=Number(task.daily_limit||0))continue;
   const [hh,mm]=clock.time.split(":").map(Number),bucket=Math.floor((hh*60+mm)/5)*5;
   scheduledFor=clock.date+"T"+String(Math.floor(bucket/60)).padStart(2,"0")+":"+String(bucket%60).padStart(2,"0");
  }
  const id=crypto.randomUUID(),result=await db.prepare("INSERT OR IGNORE INTO xuyi_publish_runs(id,task_id,scheduled_for,status) VALUES(?,?,?,'running')").bind(id,task.id,scheduledFor).run();
  if(Number(result.meta?.changes||0)===1)claimed.push({...task,run_id:id,scheduled_for:scheduledFor});
 }
 const reviewTasks=tasks.filter(t=>t.content_type==="reviews");
 return {claimed,globalReviewLimit:reviewTasks.reduce((sum,t)=>sum+Number(t.daily_limit||0),0)};
}
