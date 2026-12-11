"use strict";
const draftTools = (() => {
 const kinds=["listing","correction","event"], cities=["Huntsville","Madison","Other Madison County community"];
 function field(v, label, max, required=true){const s=typeof v==="string"?v.trim():"";if((required&&!s)||s.length>max)throw Error("Check "+label+".");return s;}
 function publicUrl(v,label){
  const s=field(v,label,500);let u;
  try{u=new URL(s);}catch{throw Error("Enter a complete HTTPS link for "+label+".");}
  if(u.protocol!=="https:"||u.username||u.password)throw Error("Use a public HTTPS link without credentials for "+label+".");
  return u.href;
 }
 function draft(values){
  const kind=values.kind, city=values.city;
  if(!kinds.includes(kind)||!cities.includes(city))throw Error("Choose the draft type and city.");
  const out={schema:1,status:"draft-not-submitted",kind,city,title:field(values.title,"the title",120),source:publicUrl(values.source,"the official source"),details:field(values.details,"the public details",600)};
  if(kind==="listing")out.category=field(values.category,"the category",80);
  if(kind==="correction")out.page=publicUrl(values.page,"the page to correct");
  if(kind==="event"){
   const date=values.date||"", time=values.time||"", d=Date.parse(date+"T12:00:00Z");
   if(!/^\d{4}-\d{2}-\d{2}$/.test(date)||!Number.isFinite(d)||new Date(d).toISOString().slice(0,10)!==date)throw Error("Choose a valid start date.");
   if(!/^([01]\d|2[0-3]):[0-5]\d$/.test(time))throw Error("Choose a valid start time.");
   if(!["free","paid","unknown"].includes(values.admission))throw Error("Choose the admission information.");
   Object.assign(out,{venue:field(values.venue,"the venue",180),date,time,timeZone:"America/Chicago",admission:values.admission,parking:field(values.parking,"parking notes",100,false)});
  }
  return out;
 }
 return {draft};
})();
if(typeof module!=="undefined")module.exports=draftTools;
if(typeof document!=="undefined"){
 const form=document.querySelector("#draft-form"),status=document.querySelector("#draft-status");
 function showKind(){for(const set of form.querySelectorAll("[data-kind]")){const active=set.dataset.kind===form.elements.kind.value;set.hidden=!active;set.disabled=!active;}}
 form.addEventListener("change",e=>{if(e.target.name==="kind")showKind();});
 form.addEventListener("reset",()=>{status.textContent="";setTimeout(showKind,0);});
 form.addEventListener("submit",e=>{
  e.preventDefault();
  try{
   const data=draftTools.draft(Object.fromEntries(new FormData(form)));
   const blob=new Blob([JSON.stringify(data,null,2)+"\n"],{type:"application/json"});
   const url=URL.createObjectURL(blob), link=document.createElement("a");
   link.href=url;link.download="huntsville-"+data.kind+"-draft.json";
   form.append(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);
   status.textContent="Draft download started. Nothing was submitted.";
  }catch(err){status.textContent=err.message;}
 });
 showKind();form.hidden=false;
}
