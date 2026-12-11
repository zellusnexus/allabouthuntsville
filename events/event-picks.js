"use strict";
const pickEngine=typeof module!=="undefined"?require("./calendar.js"):eventCalendar;
function pickSessions(events, settings, now=new Date()){
 return events.flatMap(e=>{
  if(settings.venue&&e.venue[0]!==settings.venue)return [];
  return e.times.filter(s=>pickEngine.match({city:e.city,kind:e.kind,admission:e.admission,day:s.localDate,end:s.end,status:e.status==="cancelled"?"cancelled":s.status},settings,now)).map(s=>({event:e,...s}));
 }).sort((a,b)=>Date.parse(a.start)-Date.parse(b.start));
}
if(typeof module!=="undefined")module.exports={pickSessions};
if(typeof document!=="undefined"){
 const host=document.querySelector("[data-event-picks]"), status=document.querySelector("[data-picks-status]");
 if(host&&status)fetch("../events.json").then(r=>{if(!r.ok)throw Error("Cannot load dates.");return r.json();}).then(data=>{
  const fmt=new Intl.DateTimeFormat("en-US",{timeZone:"America/Chicago",weekday:"short",month:"short",day:"numeric",hour:"numeric",minute:"2-digit"});
  let count=0;
  for(const row of pickSessions(data.events,host.dataset)){
   const e=row.event;if(!/^[a-z0-9-]+$/.test(e.id))continue;
   const card=document.createElement("article"), a=document.createElement("a"), h=document.createElement("h3"), info=document.createElement("p"), cost=document.createElement("p"), col=document.createElement("div"), details=document.createElement("p");
   card.className="card";info.className="meta";info.textContent=fmt.format(new Date(row.start))+" CT · "+e.city;
   a.href="../"+e.id+"/";a.textContent=e.name;h.append(a);
   details.textContent=e.venue[0];col.append(info,h,details);
   cost.textContent=[{free:"Free admission",paid:"Paid ticket",unknown:"Admission not stated"}[e.admission],e.parking].filter(Boolean).join(" · ");
   card.append(col,cost);host.append(card);count++;
  }
  status.textContent=count?count+(count===1?" verified date":" verified dates"):"No verified dates match right now. Check the main calendar or the organizer’s schedule.";
 }).catch(()=>{status.textContent="Dates couldn’t load. Open the calendar or the organizer’s website instead.";});
}
