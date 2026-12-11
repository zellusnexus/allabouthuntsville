#!/usr/bin/env python3
"""Verify a synthetic time change and cancellation, without writing any site file."""
import copy
import json
import runpy
import subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
events=runpy.run_path(str(ROOT/"scripts/build-events.py"))
index=runpy.run_path(str(ROOT/"scripts/build-index.py"))
original=json.loads((ROOT/"events/events.json").read_text())
candidate=copy.deepcopy(original)
event=candidate["events"][0]
session=event["times"][1]
session.update(start="2026-12-14T12:30:00-06:00",end="2026-12-14T17:00:00-06:00",localDate="2026-12-14",sequence=1)
event["times"][0].update(status="cancelled",sequence=1)
out=events["outputs"](candidate)
cal=out[ROOT/"events/index.html"]
detail=out[ROOT/"events/christkindlmarket/index.html"]
moved=out[ROOT/"events/christkindlmarket/session-2.ics"]
cancelled=out[ROOT/"events/christkindlmarket/session-1.ics"]
assert 'data-day="2026-12-14"' in cal
assert '12:30 PM' in detail
assert 'DTSTART:20261214T183000Z\r\n' in moved
assert 'SEQUENCE:1\r\n' in moved
assert f'UID:{session["uid"]}\r\n' in moved
assert 'STATUS:CANCELLED\r\n' in cancelled
assert 'data-status="cancelled"' in cal
assert 'href="./session-1.ics"' not in detail
for path,value in out.items():
    if path.suffix==".ics":
        assert all(len(line)<=75 for line in value.encode().split(b"\r\n"))
dupe=copy.deepcopy(candidate)
one=copy.deepcopy(dupe["events"][0]["times"][0])
one.update(id="session-10",uid="duplicate-fixture@zellusnexus.github.io")
dupe["events"][0]["times"].append(one)
wrong_offset=copy.deepcopy(candidate)
wrong_offset["events"][0]["times"][0]["start"]="2026-12-11T17:00:00-05:00"
for bad in (dupe,wrong_offset):
    try:
        events["check_manifest"](bad)
    except ValueError:
        pass
    else:
        raise AssertionError("Invalid event manifest passed")
search=index["build_index"](index["pages"](),candidate)
fixture={"events":candidate["events"],"search":search}
node=r"""
const assert=require("node:assert/strict"), fs=require("node:fs");
const {events,search}=JSON.parse(fs.readFileSync(0,"utf8"));
const {nextDates}=require("./assets/home-events.js");
const {pickSessions}=require("./events/event-picks.js");
const {results}=require("./search/search.js");
const before=new Date("2026-12-14T17:00:00Z");
assert.equal(nextDates(events,before,99).find(e=>e.id==="christkindlmarket").next.start,"2026-12-14T12:30:00-06:00");
assert.equal(pickSessions(events,{venue:"The Orion Amphitheater",date:"today"},before)[0].start,"2026-12-14T12:30:00-06:00");
assert.equal(pickSessions(events,{venue:"The Orion Amphitheater",date:"today"},new Date("2026-12-11T20:00:00Z")).length,0);
assert.equal(results(search,"Christkindlmarket","Event","",before).length,1);
assert.equal(results(search,"Christkindlmarket","Event","",new Date("2026-12-14T23:00:01Z")).length,0);
"""
subprocess.run(["node","-e",node],cwd=ROOT,input=json.dumps(fixture),text=True,check=True)
assert json.loads((ROOT/"events/events.json").read_text())==original
print("Synthetic move/cancel propagated across cards, detail, ICS, home, venue, and search; fixture not published")
