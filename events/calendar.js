"use strict";
const eventCalendar = (() => {
 const zone = new Intl.DateTimeFormat("en-US", {timeZone:"America/Chicago",year:"numeric",month:"2-digit",day:"2-digit"});
 function localDay(date){const o=Object.fromEntries(zone.formatToParts(date).map(p=>[p.type,p.value]));return o.year+"-"+o.month+"-"+o.day;}
 function shift(ymd,days){const d=new Date(ymd+"T12:00:00Z");d.setUTCDate(d.getUTCDate()+days);return d.toISOString().slice(0,10);}
 function match(e,f,now){
  const expired=e.status==="cancelled"||Date.parse(e.end)<=now.getTime();
  if(f.date==="past"?!expired:expired)return false;
  if((f.city&&e.city!==f.city)||(f.kind&&e.kind!==f.kind)||(f.admission&&e.admission!==f.admission))return false;
  const today=localDay(now);
  if(f.date==="today")return e.day===today;
  if(f.date==="week")return e.day>=today&&e.day<=shift(today,6);
  if(f.date==="weekend"){
    const weekday=new Date(today+"T12:00:00Z").getUTCDay();
    const fri=shift(today,weekday===0?-2:weekday===6?-1:(5-weekday));
    return e.day>=fri&&e.day<=shift(fri,2);
  }
  return true;
 }
 return {localDay,shift,match};
})();
if(typeof module!=="undefined")module.exports=eventCalendar;
if(typeof document!=="undefined"){
 const form=document.querySelector("#event-filters"), status=document.querySelector("#event-count"), cards=[...document.querySelectorAll(".event-card")];
 if(form&&status){
  const names=["date","city","kind","admission"];
  function readUrl(){const p=new URLSearchParams(location.search);for(const n of names){const e=form.elements[n],v=p.get(n)||"";e.value=[...e.options].some(x=>x.value===v)?v:"";}}
  function draw(save){const f=Object.fromEntries(names.map(n=>[n,form.elements[n].value]));const now=new Date();let count=0;
   for(const c of cards){c.hidden=!eventCalendar.match(c.dataset,f,now);if(!c.hidden)count++;}
   document.querySelector("#calendar-heading").textContent=f.date==="past"?"Past dates":"Upcoming dates";
   status.textContent=count?count+(count===1?" date":" dates")+(f.date==="past"?" in the archive":" found"):"No dates match. Try another filter or choose Past dates.";
   if(save){const url=new URL(location.href);for(const n of names){if(f[n])url.searchParams.set(n,f[n]);else url.searchParams.delete(n);}history.replaceState(null,"",url);}
  }
  form.addEventListener("change",()=>draw(true));form.addEventListener("submit",e=>{e.preventDefault();draw(true);});
  form.addEventListener("reset",e=>{e.preventDefault();for(const n of names)form.elements[n].value="";draw(true);});
  window.addEventListener("popstate",()=>{readUrl();draw(false);});readUrl();draw(false);form.hidden=false;
  setInterval(()=>draw(false),60000);
 }
}
