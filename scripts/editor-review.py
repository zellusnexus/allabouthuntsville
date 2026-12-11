#!/usr/bin/env python3
"""Print a review-only editorial queue; no requests, edits, or publishing."""
from argparse import ArgumentParser, ArgumentTypeError
from datetime import date, datetime
import json
from pathlib import Path
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1]
CENTRAL=ZoneInfo("America/Chicago")

def timestamp(value):
    try:
        parsed=datetime.fromisoformat(value)
    except ValueError as exc:
        raise ArgumentTypeError("use an ISO date and time with an offset") from exc
    if parsed.tzinfo is None:
        raise ArgumentTypeError("include the UTC offset or Z")
    return parsed.astimezone(CENTRAL)

def read_records(root):
    return [json.loads((root/file).read_text(encoding="utf-8")) for file in ("events/events.json","resources/sources.json")]

def public_source(value):
    u=urlsplit(value)
    if u.scheme!="https" or not u.hostname or u.username or u.password:
        raise ValueError(f"Not a public HTTPS source: {value}")
    return value

def queue(manifest,resources,as_of):
    local=as_of.astimezone(CENTRAL)
    now=as_of.timestamp()
    horizon=now+48*60*60
    today=local.date()
    next_events=[]; counts={"expired":0,"cancelled":0,"other-upcoming":0}
    source_registry={}
    def remember(url,kind,record):
        url=public_source(url)
        row=source_registry.setdefault(url,{"url":url,"uses":[],"automation":"manual review only; no ingestion authorized"})
        use={"kind":kind,"record":record}
        if use not in row["uses"]:row["uses"].append(use)
    for e in manifest["events"]:
        remember(e["source"],"event organizer",e["name"])
        if e.get("costSource"):remember(e["costSource"],"admission evidence",e["name"])
        checked=date.fromisoformat(e.get("verified",manifest["verified"]))
        if checked>today:
            raise ValueError(f"Future verification date for {e['id']}")
        for s in e["times"]:
            start,end=timestamp(s["start"]),timestamp(s["end"])
            if e.get("status")=="cancelled" or s.get("status")=="cancelled":
                counts["cancelled"]+=1
                continue
            if end.timestamp()<=now:
                counts["expired"]+=1
                continue
            if start.timestamp()>horizon:
                counts["other-upcoming"]+=1
                continue
            status="In progress" if start.timestamp()<=now else "Today" if start.date()==today else "Next 48 hours"
            next_events.append({"event":e["name"],"status":status,"localStart":start.isoformat(),
                                "localEnd":end.isoformat(),"city":e["city"],"url":e["source"],
                                "admissionSource":e.get("costSource"),"checked":checked.isoformat(),
                                "checkDue":checked<today})
    items=[]
    for section in resources["sections"]:
        for name,owner,_,url in section["links"]:
            remember(url,"official resource",name)
            checked=date.fromisoformat(section.get("verified",resources["verified"]))
            if checked>today:raise ValueError(f"Future verification date for {name}")
            items.append({"title":name,"owner":owner,"section":section["id"],"url":url,
                          "checked":checked.isoformat(),"checkDue":(today-checked).days>=30})
    return {"asOfCentral":local.isoformat(),"eventReview":sorted(next_events,key=lambda x:datetime.fromisoformat(x["localStart"])),
            "eventCountsOutsideQueue":counts,"resourceReview":items,
            "sourceRegister":sorted(source_registry.values(),key=lambda x:x["url"])}

def markdown(q):
    out=["# Editorial review queue","",f"As of {q['asOfCentral']} (Central). Offline flagging only; no sources were fetched.","",
         "## Events today and within 48 hours",""]
    for e in q["eventReview"]:
        status="recheck due" if e["checkDue"] else "checked today; verify changes before publishing"
        out.append(f"- **{e['status']}: {e['event']}** ({e['city']}), {e['localStart']} to {e['localEnd']}. Last checked {e['checked']}; {status}. [Organizer]({e['url']}).")
        if e["admissionSource"]:out.append(f"  - [Separate admission evidence]({e['admissionSource']}). Check parking independently.")
    if not q["eventReview"]:out.append("- No upcoming sessions within the review window.")
    stats=q["eventCountsOutsideQueue"]
    out.extend(["",f"Outside this queue: {stats['other-upcoming']} later, {stats['expired']} expired, {stats['cancelled']} cancelled.",
                "","## Official resource links due for review (30 days)",""])
    stale=[r for r in q["resourceReview"] if r["checkDue"]]
    out.extend(f"- [{r['title']}]({r['url']}) — {r['owner']}, last checked {r['checked']}." for r in stale)
    if not stale:out.append("- None flagged.")
    out.extend(["",f"Use `--format json` for all {len(q['resourceReview'])} links and {len(q['sourceRegister'])} distinct source URLs.",""])
    return "\n".join(out)

def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--as-of",type=timestamp,default=datetime.now(CENTRAL))
    parser.add_argument("--format",choices=("markdown","json"),default="markdown")
    args=parser.parse_args()
    result=queue(*read_records(ROOT),args.as_of)
    print(json.dumps(result,indent=2,ensure_ascii=False) if args.format=="json" else markdown(result))

if __name__=="__main__":
    main()
