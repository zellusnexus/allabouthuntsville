"use strict";
const assert=require("node:assert/strict");
const {results}=require("../search/search.js");
const items=require("../search/index-data.json");
const before=new Date("2026-12-11T20:00:00Z"), after=new Date("2027-01-01T18:00:00Z");
const result=(q,k="",c="",d=before)=>results(items,q,k,c,d);
assert.equal(result("snail")[0].path,"directory/snail-on-the-wall/");
assert.equal(result("christkindlmarket","Event").length,1);
assert.equal(result("christkindlmarket","Event","",after).length,0);
assert.ok(result("","Event","Madison").some(e=>e.path==="events/yappy-hour/"));
assert.ok(result("","Event","Madison").every(e=>e.city==="Madison"));
assert.ok(result("park","Listing","Madison").some(x=>x.path==="directory/dublin-park/"));
assert.ok(result("market","Event","Huntsville").some(x=>x.path==="events/winter-solstice-market/"));
assert.equal(result("").length,0);
assert.ok(!result("snail","Listing","Madison").length);
for (const city of ["Madison","Huntsville"]) {
  const hit=result("garrison","Listing",city);
  assert.deepEqual(hit.map(x=>x.path),["directory/garrison-and-garrison/"]);
  assert.equal(hit[0].city,"");
  assert.deepEqual(hit[0].serviceCities,["Huntsville","Madison"]);
}
assert.ok(!result("north alabama glass in madison","Listing","Huntsville").some(x=>x.path==="directory/north-alabama-glass-madison/"));
console.log("16 site-search assertions passed");
