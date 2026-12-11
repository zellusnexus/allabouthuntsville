"use strict";
const assert=require("node:assert/strict");
const {match,localDay,shift}=require("../events/calendar.js");
const events=require("../events/events.json").events;
const values=events.flatMap(e=>e.times.map(t=>({city:e.city,kind:e.kind,admission:e.admission,day:t.localDate,end:t.end,id:e.id})));
function visible(filters,now){return values.filter(e=>match(e,filters,new Date(now)));}
assert.deepEqual([...new Set(visible({date:"weekend"},"2026-12-11T20:00:00Z").map(e=>e.day))].sort(),["2026-12-11","2026-12-12","2026-12-13"]);
assert.equal(visible({date:"weekend"},"2026-12-12T04:00:00Z").some(e=>e.day==="2026-12-11"),false);
assert.equal(visible({date:"weekend",admission:"free"},"2026-12-14T17:00:00Z").some(e=>e.id==="winter-solstice-market"),true);
assert.equal(visible({date:"weekend"},"2026-12-13T15:00:00Z").length,1);
assert.equal(visible({date:"past"},"2027-01-01T12:00:00Z").length,values.length);
assert.equal(visible({},"2027-01-01T12:00:00Z").length,0);
assert.equal(localDay(new Date("2027-03-14T05:59:00Z")),"2027-03-13");
assert.equal(localDay(new Date("2027-03-14T06:01:00Z")),"2027-03-14");
assert.equal(shift("2027-03-13",2),"2027-03-15");
const market=events.find(e=>e.id==="winter-solstice-market");
assert.equal(market.admission,"free");
assert.match(market.parking,/\$10/);
console.log("11 calendar/date/price assertions passed");
