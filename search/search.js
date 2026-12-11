"use strict";
const siteSearch = (() => {
 function normalize(s) {
  return s.normalize("NFKD").replace(/\p{M}+/gu,"").toLowerCase()
   .replace(/['\u2019]/g,"").replace(/[^\p{L}\p{N}]+/gu," ").trim();
 }
 function results(index, query, kind, city, now=new Date()) {
  const q=normalize(query).slice(0,120), parts=q.split(" ").filter(Boolean), time=now.getTime();
  if(!parts.length&&!kind&&!city) return [];
  const hits=[];
  for(const item of index) {
   if(kind&&item.kind!==kind) continue;
   const serviceCities=item.serviceCities||[];
   const cityMatch=item.city===city||serviceCities.includes(city);
   if(city&&(item.kind==="Listing"?!cityMatch:item.city&&!cityMatch)) continue;
   if(item.kind==="Event"&&!(item.ends||[]).some(end=>Date.parse(end)>time)) continue;
   const title=normalize(item.title), cityName=normalize(item.city), fields=normalize([item.title,item.city,item.kind,item.keywords,item.summary,...serviceCities].join(" "));
   if(!parts.every(s=>fields.includes(s)))continue;
   let score=(title===q?30:0)+(q&&title.startsWith(q)?12:0)+(q&&title.includes(q)?6:0);
   for (const token of parts) { if(title.split(" ").includes(token))score+=4; if(cityName===token)score+=2; }
   if(city&&cityMatch)score+=2;
   hits.push({item,score});
  }
  return hits.sort((a,b)=>b.score-a.score||a.item.title.localeCompare(b.item.title)).map(h=>h.item);
 }
 return {normalize,results};
})();
if(typeof module!=="undefined")module.exports=siteSearch;
if(typeof document!=="undefined"){
 const form=document.querySelector("#site-search");
 const hits=document.querySelector("#search-results"), status=document.querySelector("#search-status");
 const names=["q","kind","city"], base=new URL("../",location.href);
 let index=[];
 function readUrl(){
  const p=new URLSearchParams(location.search);
  for(const name of names){const field=form.elements[name],v=p.get(name)||"";
   field.value=field.options&&!Array.from(field.options).some(o=>o.value===v)?"":v.slice(0,120);
  }
 }
 function render(save){
  const [q,kind,city]=names.map(n=>form.elements[n].value.trim());
  if(save){const p=new URL(location.href);[q,kind,city].forEach((v,i)=>v?p.searchParams.set(names[i],v):p.searchParams.delete(names[i]));history.replaceState(null,"",p);}
  hits.replaceChildren(); const match=siteSearch.results(index,q,kind,city);
  if(!siteSearch.normalize(q)&&!kind&&!city){status.textContent="Enter a keyword or choose a filter.";return;}
  status.textContent=match.length?match.length+(match.length===1?" result":" results"):"No matches. Try another keyword or clear a filter.";
  for(const item of match){
   const href=new URL(item.path,base);
   if(href.origin!==base.origin||!href.pathname.startsWith(base.pathname))continue;
   const li=document.createElement("li"), heading=document.createElement("h2"), a=document.createElement("a"), meta=document.createElement("p"), summary=document.createElement("p");
   a.href=href.href; a.textContent=item.title; heading.append(a); meta.className="meta"; meta.textContent=[item.kind,item.locationLabel||item.city].filter(Boolean).join(" · "); summary.textContent=item.summary;
   li.append(meta,heading,summary); hits.append(li);
  }
 }
 async function start(){
  try {
   const res=await fetch("./index-data.json");
   if(!res.ok)throw Error("Search data unavailable");
   index=await res.json();
   if(!Array.isArray(index))throw Error("Search data invalid");
   readUrl();render(false);form.hidden=false;
   form.addEventListener("submit",e=>{e.preventDefault();render(true);});
   form.addEventListener("change",e=>{if(e.target.tagName==="SELECT")render(true);});
   form.addEventListener("reset",e=>{e.preventDefault();for(const n of names)form.elements[n].value="";render(true);});
   window.addEventListener("popstate",()=>{readUrl();render(false);});
  }catch{status.textContent="Search is unavailable. Use the directory or events links below.";}
 }
 start();
}
