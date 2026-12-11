"use strict";
function nextDates(events, now = new Date(), max = 3) {
 return events.map(event=>{
  const next=event.times.filter(s=>event.status!=="cancelled"&&s.status!=="cancelled"&&Date.parse(s.end)>now.getTime()).sort((a,b)=>Date.parse(a.start)-Date.parse(b.start))[0];
  return next?{...event,next}:null;
 }).filter(Boolean).sort((a,b)=>Date.parse(a.next.start)-Date.parse(b.next.start)).slice(0,max);
}
if(typeof module!=="undefined")module.exports={nextDates};
if(typeof document!=="undefined"){
 const output=document.querySelector("[data-upcoming]");
 if(output)fetch("./events/events.json").then(r=>{if(!r.ok)throw Error("Calendar unavailable");return r.json();}).then(data=>{
  const format = new Intl.DateTimeFormat("en-US",{timeZone:"America/Chicago",weekday:"short",month:"short",day:"numeric",hour:"numeric",minute:"2-digit"});
  for(const item of nextDates(data.events)){
   if(!/^[a-z0-9-]+$/.test(item.id))continue;
   const card=document.createElement("article"), meta=document.createElement("p"), heading=document.createElement("h3"), anchor=document.createElement("a"), summary=document.createElement("p");
   card.className="card";meta.className="meta";meta.textContent=format.format(new Date(item.next.start))+" CT · "+item.city;
   anchor.href="./events/"+item.id+"/";anchor.textContent=item.name;heading.append(anchor);summary.textContent=item.summary;card.append(meta,heading,summary);output.append(card);
  }
 }).catch(()=>{});
}
