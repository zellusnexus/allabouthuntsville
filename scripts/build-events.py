#!/usr/bin/env python3
"""Render public calendar cards, detail pages, and ICS from reviewed JSON."""
import argparse
import html
import json
import re
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import quote, urlsplit
from zoneinfo import ZoneInfo
from site_navigation import apply_navigation

ROOT = Path(__file__).resolve().parents[1]
ZONE = ZoneInfo("America/Chicago")
ADMISSION = {"free": "Free admission", "paid": "Paid ticket", "unknown": "Admission not stated"}
ID = re.compile(r"^[a-z0-9][a-z0-9-]{0,99}$")
SESSION_ID = re.compile(r"^session-[1-9][0-9]*$")
UID = re.compile(r"^[a-zA-Z0-9\-]+@[a-zA-Z0-9.\-]+$")
BEGIN, END = "<!-- generated:calendar-cards -->", "<!-- /generated:calendar-cards -->"
def esc(v):
    return html.escape(str(v), quote=True)
def source_url(u):
    if not isinstance(u, str) or any(x in u for x in "\n\r\t"):
        raise ValueError("Expected an official public source URL")
    v = urlsplit(u)
    if v.scheme != "https" or not v.hostname or v.username or v.password:
        raise ValueError(f"Source must be an HTTPS link without credentials: {u!r}")
    return u
def as_local(value):
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        raise ValueError("Event time requires an explicit offset")
    at_venue = parsed.astimezone(ZONE)
    if (at_venue.replace(tzinfo=None) != parsed.replace(tzinfo=None)
            or at_venue.utcoffset() != parsed.utcoffset()):
        raise ValueError(f"Time does not match its America/Chicago offset: {value}")
    return parsed
def is_cancelled(e, s):
    return e.get("status") == "cancelled" or s.get("status") == "cancelled"
def check_manifest(data):
    if data.get("timeZone") != "America/Chicago":
        raise ValueError("The calendar must use America/Chicago")
    date.fromisoformat(data["verified"])
    ids, uids, occurrences, source_times = set(), set(), set(), set()
    for e in data["events"]:
        slug = e["id"]
        if not ID.fullmatch(slug) or slug in ids:
            raise ValueError(f"Invalid or duplicate event id: {slug}")
        ids.add(slug)
        if e["city"] not in ("Huntsville", "Madison") or e["admission"] not in ADMISSION or not e["kind"]:
            raise ValueError(f"Invalid city, category, or admission: {slug}")
        if e["kind"] not in ("Market", "Library", "Holiday"):
            raise ValueError(f"Add the category to the calendar filter before using it: {slug}")
        if e.get("status", "scheduled") not in ("scheduled", "cancelled"):
            raise ValueError(f"Invalid status: {slug}")
        for key in ("name", "summary", "tip"):
            if not isinstance(e.get(key), str) or not e[key].strip():
                raise ValueError(f"Missing {key}: {slug}")
        if not isinstance(e.get("venue"), list) or len(e["venue"]) != 2 or not all(isinstance(x,str) and x.strip() for x in e["venue"]):
            raise ValueError(f"Venue name and address required: {slug}")
        if "parking" in e and not isinstance(e["parking"], str):
            raise ValueError(f"Parking must be separate text: {slug}")
        source_url(e["source"])
        if "costSource" in e:
            source_url(e["costSource"])
        if "profile" in e and (not ID.fullmatch(e["profile"]) or not (ROOT / "directory" / e["profile"] / "index.html").is_file()):
            raise ValueError(f"Unknown directory profile: {slug}")
        if "venueGuide" in e and (not ID.fullmatch(e["venueGuide"]) or not (ROOT / "events" / e["venueGuide"] / "index.html").is_file()):
            raise ValueError(f"Unknown venue guide: {slug}")
        keys = set()
        if not e["times"]:
            raise ValueError(f"No event sessions: {slug}")
        for s in e["times"]:
            key, uid = s["id"], s["uid"]
            if not SESSION_ID.fullmatch(key) or key in keys or not UID.fullmatch(uid) or uid in uids:
                raise ValueError(f"Invalid or repeated calendar session id/UID: {slug}/{key}")
            keys.add(key)
            uids.add(uid)
            if s.get("status","scheduled") not in ("scheduled","cancelled") or type(s.get("sequence",0)) is not int or s.get("sequence",0)<0:
                raise ValueError(f"Invalid session status or revision: {slug}/{key}")
            a,z = as_local(s["start"]), as_local(s["end"])
            if s["localDate"] != a.date().isoformat() or z.astimezone(timezone.utc) <= a.astimezone(timezone.utc):
                raise ValueError(f"Invalid local date or end time: {slug}/{key}")
            instant=a.astimezone(timezone.utc)
            match=(" ".join(re.findall(r"\w+",e["name"].casefold())),e["venue"][0].casefold(),instant)
            by_source=(e["source"],e["venue"][0].casefold(),instant)
            if match in occurrences or by_source in source_times:
                raise ValueError(f"Suspected duplicate occurrence: {slug}/{key}")
            occurrences.add(match)
            source_times.add(by_source)
    return data["events"]

def day(value):
    d = datetime.fromisoformat(value)
    return f"{d:%a, %b} {d.day}"
def time(value):
    d = datetime.fromisoformat(value)
    clock = d.strftime("%I:%M %p").lstrip("0").replace(":00 ", " ")
    return clock
def span(s):
    end = (" "+day(s["end"])+" " if s["start"][:10]!=s["end"][:10] else "")
    return f"{time(s['start'])}–{end}{time(s['end'])} CT"
def sort_time(s):
    return datetime.fromisoformat(s["start"]).astimezone(timezone.utc)
def overview_card(e,s):
    cancelled=is_cancelled(e,s)
    cost=("Cancelled" if cancelled else ADMISSION[e["admission"]])
    parking=" · "+esc(e["parking"]) if e.get("parking") else ""
    state="cancelled" if cancelled else "scheduled"
    return (f'<article class="card event-card" data-city="{esc(e["city"])}" data-kind="{esc(e["kind"])}" '
            f'data-admission="{esc(e["admission"])}" data-day="{esc(s["localDate"])}" data-end="{esc(s["end"])}" data-status="{state}">'
            f'<div class="card-body"><p class="date"><time datetime="{esc(s["start"])}">{day(s["start"])}</time> · {span(s)}</p>'
            f'<h3><a href="./{e["id"]}/">{esc(e["name"])}</a></h3><p class="meta">{esc(e["city"])} · {esc(e["kind"])} · {cost}</p>'
            f'<p>{esc(e["venue"][0])}{parking}</p><p>{esc(e["summary"])}</p></div></article>')
def detail_page(e,template,verified):
    src=esc(e["source"])
    cancelled=all(is_cancelled(e,s) for s in e["times"])
    state="Cancelled" if cancelled else ADMISSION[e["admission"]]
    intro=f'{esc(e["city"])} · {esc(e["kind"])} · {state}'
    if e.get("profile"):
        venue=f'<a href="../../directory/{e["profile"]}/">{esc(e["venue"][0])}</a>'
    elif e.get("venueGuide"):
        venue=f'<a href="../{e["venueGuide"]}/">{esc(e["venue"][0])}</a>'
    else:
        venue=esc(e["venue"][0])
    line=f'<p><strong>Admission:</strong> {ADMISSION[e["admission"]]}.</p>'
    if e.get("costSource"):
        line+=f'<p><a href="{esc(e["costSource"])}">See the organizer’s calendar for admission</a>.</p>'
    if e.get("parking"):
        line+=f'<p><strong>Parking:</strong> {esc(e["parking"])}</p>'
    warning='<p class="tag">Cancelled. Check the organizer for updates.</p>' if cancelled else ''
    rows=[]
    for s in sorted(e["times"],key=sort_time):
        action="Cancelled" if is_cancelled(e,s) else f'<a href="./{s["id"]}.ics" download>Add {day(s["start"])} to calendar</a>'
        rows.append(f'<li><time datetime="{esc(s["start"])}">{day(s["start"])}, {span(s)}</time> · {action}</li>')
    body=(f'<section class="hero"><div class="wrap"><div><p class="tag">{intro}</p><h1>{esc(e["name"])}</h1>'
          f'{warning}<p>{esc(e["summary"])}</p><div class="buttons"><a class="cta" href="{src}">Organizer information</a>'
          f'<a class="cta" href="https://www.google.com/maps/dir/?api=1&amp;destination={quote(e["venue"][1],safe="")}">Get directions</a></div>'
          f'</div></div></section><section class="section wrap"><h2>{"Entry window" if e.get("window") else "Dates and times"}</h2>'
          f'<ul>{"".join(rows)}</ul><p><strong>Location:</strong> {venue}, {esc(e["venue"][1])}</p>{line}<p>{esc(e["tip"])}</p>'
          f'<p><small>Schedule checked {esc(verified)}. Confirm changes on the organizer’s site.</small></p>'
          '<aside class="next"><p>Calendar files are reminders, not tickets or registrations.</p><a href="../">Back to the events calendar</a></aside></section>')
    return template.replace("{{TITLE}}",esc(e["name"])).replace("{{BODY}}",body)

def i_text(s):
    return s.replace("\\","\\\\").replace("\r\n","\n").replace("\r","\n").replace("\n","\\n").replace(",","\\,").replace(";","\\;")
def fold(l):
    lines=[]; buf=""; n=0
    for c in l:
        size=len(c.encode())
        if n+size>75:
            lines.append(buf);buf=" ";n=1
        buf+=c;n+=size
    return "\r\n".join([*lines,buf])
def utc(iso):
    return datetime.fromisoformat(iso).astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
def calendar_file(e,s,verified):
    fields=["BEGIN:VCALENDAR","VERSION:2.0","PRODID:-//All About Huntsville and Madison County//Events//EN","CALSCALE:GREGORIAN","BEGIN:VEVENT",
            f'UID:{s["uid"]}',"DTSTAMP:"+verified.replace("-","")+"T000000Z",f'SEQUENCE:{s.get("sequence",0)}',
            "STATUS:"+("CANCELLED" if is_cancelled(e,s) else "CONFIRMED"),"DTSTART:"+utc(s["start"]),"DTEND:"+utc(s["end"]),
            "SUMMARY:"+i_text(e["name"]),"DESCRIPTION:"+i_text(e["tip"]+"\nOrganizer: "+e["source"]),
            "LOCATION:"+i_text(", ".join(e["venue"])),f'URL:https://zellusnexus.github.io/allabouthuntsville/events/{e["id"]}/',"END:VEVENT","END:VCALENDAR"]
    return "\r\n".join(map(fold,fields))+"\r\n"
def outputs(data):
    events=check_manifest(data)
    index=(ROOT/"events/index.html").read_text(encoding="utf-8")
    prefix,separator,rest=index.partition(BEGIN)
    if not separator or END not in rest:
        raise ValueError("Generated card boundaries missing")
    _,_,suffix=rest.partition(END)
    sessions=sorted(((e,s) for e in events for s in e["times"]),key=lambda pair:sort_time(pair[1]))
    outs={ROOT/"events/index.html":prefix+BEGIN+"\n"+"\n".join(overview_card(e,s) for e,s in sessions)+"\n"+END+suffix}
    template=(ROOT/"scripts/templates/event-detail.tmpl").read_text(encoding="utf-8")
    for e in events:
        folder=ROOT/"events"/e["id"]
        path=folder/"index.html"
        outs[path]=apply_navigation(detail_page(e,template,data["verified"]),path.relative_to(ROOT))
        for s in e["times"]:
            outs[folder/(s["id"]+".ics")]=calendar_file(e,s,data["verified"])
    return outs

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    data=json.loads((ROOT/"events/events.json").read_text(encoding="utf-8"))
    rendered=outputs(data)
    stale=set((ROOT/"events").glob("*/session-*.ics"))-set(rendered)
    if stale:
        raise SystemExit("Untracked event session files; keep them as cancelled or remove explicitly: "+", ".join(sorted(str(x.relative_to(ROOT)) for x in stale)))
    for path,value in rendered.items():
        if args.check:
            if not path.is_file() or path.read_bytes()!=value.encode("utf-8"):
                raise SystemExit(f"Outdated generated event output: {path.relative_to(ROOT)}")
        else:
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(value.encode("utf-8"))
    print(f'{len(data["events"])} reviewed event records, {sum(len(x["times"]) for x in data["events"])} calendar sessions')
if __name__=="__main__":
    main()
