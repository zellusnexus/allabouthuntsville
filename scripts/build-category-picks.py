#!/usr/bin/env python3
"""Publish reviewed, unranked four-business comparison pages from editorial records."""
import argparse
from datetime import date
import html
import json
from pathlib import Path
import re
from site_navigation import apply_navigation
from directory_records import read_records
from directory_profiles import directions, tel
from business_pages import absolute, guide_paths

ROOT=Path(__file__).resolve().parents[1]
VALID=re.compile(r"^[a-z0-9][a-z0-9-]*$")
def e(v):
    return html.escape(v,quote=True)

def generate(data):
    local_date=date.fromisoformat(data["verified"])
    records={r["slug"]:r for r in read_records()}
    result={}
    canonical=guide_paths()
    for g in data["guides"]:
        slug=g["slug"]
        if not VALID.fullmatch(slug) or len(g["picks"])!=4 or len({x[0] for x in g["picks"]})!=4 or len({x[1].casefold() for x in g["picks"]})!=4:
            raise ValueError(f"{slug}: expected four different businesses, not branches")
        cards=[]
        all_branches=set()
        disclosures=g.get("disclosures",{})
        if any(x not in {p[0] for p in g["picks"]} for x in disclosures):
            raise ValueError(f"{slug}: disclosure does not match a pick")
        for brand,name,occasion,area,reason,branches in g["picks"]:
            if not branches or not occasion or not reason:
                raise ValueError(f"{slug}: missing recommendation details for {brand}")
            actions=[]
            for branch,label in branches:
                if (not VALID.fullmatch(branch) or branch in all_branches or
                    not (ROOT/"directory"/branch/"index.html").is_file()):
                    raise ValueError(f"{slug}: duplicate or missing profile {branch}")
                all_branches.add(branch)
                actions.append(f'<li><a href="../{branch}/">{e(label)}</a></li>')
            shortcuts=""
            if len(branches)==1 and branches[0][0] in records:
                row=records[branches[0][0]]
                profile=row.get("profile",{})
                shortcuts=f'<a href="{e(row["source"])}">Official website</a>'
                if profile.get("address"):
                    shortcuts+=f'<a href="{e(directions(profile["address"]))}">Directions</a>'
                elif profile.get("phone"):
                    shortcuts+=f'<a href="{tel(profile["phone"])}">Call</a>'
                shortcuts=f'<div class="dir-actions">{shortcuts}</div>'
            disclosure=disclosures.get(brand)
            featured=" client-pick" if disclosure else ""
            notice=f'<p class="pick-disclosure">{e(disclosure)}</p>' if disclosure else ""
            cards.append(f'<article class="card directory-pick{featured}" data-business="{e(brand)}">{notice}<p class="meta">{e(area)} · {e(occasion)}</p><h3>{e(name)}</h3><p>{e(reason)}</p><ul>{"".join(actions)}</ul>{shortcuts}</article>')
        faqs="".join(f'<details class="card"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q,a in g["faqs"])
        related="".join(f'<a href="../{e(path)}/">{e(label)}</a>' for path,label in g.get("related",[]))
        image=""
        if g.get("photo"):
            src,w,h,alt,caption,creator,file,version=g["photo"]
            photo_note=g.get("photo_note","Resized; a local scene, not a restaurant photo.")
            image=(f'<figure class="photo" style="margin:1.4rem 0;max-width:42rem"><img src="{e(src)}" width="{int(w)}" height="{int(h)}" loading="lazy" alt="{e(alt)}">'
                   f'<figcaption><a href="{e(file)}">{e(caption)}</a> by {e(creator)}, <a href="https://creativecommons.org/licenses/by-sa/{e(version)}/">CC BY-SA {e(version)}</a>. {e(photo_note)}</figcaption></figure>')
        if g.get("illustration"):
            src, caption=g["illustration"]
            image=(f'<figure class="photo" style="margin:1.4rem 0;max-width:42rem"><img src="{e(src)}" width="480" height="235" loading="lazy" alt="">'
                   f'<figcaption>{e(caption)}</figcaption></figure>')
        kicker=g.get("kicker","Restaurant directory")
        parent,parent_label=g.get("parent",["food-drink","All food and drink"])
        dest=Path("directory")/slug/"index.html"
        if ROOT/dest in result:raise ValueError(f"Repeated category path {slug}")
        comparison_only=g.get("comparison_only",False)
        cta="Compare restaurants" if slug == "barbecue" else ("Compare the four options" if comparison_only else "Compare the four picks")
        checked_subject="Menu and location details" if parent=="food-drink" else "Service and visitor details"
        methodology=(f"{checked_subject} checked on {local_date.isoformat()}. This is a directory comparison, not a review ranking." if comparison_only else
                     f"How we chose: each spot offers something different for the reader’s plans. We checked official {('location and menu' if parent == 'food-drink' else 'service and visitor')} details on {local_date.isoformat()}. This is an editorial shortlist, not a review ranking or a claim that we visited each place.")
        footer="Local guide" if comparison_only else "Independent local guide"
        doc=(
            '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<meta name="description" content="{e(g["desc"])}"><title>{e(g["title"])} | All About Huntsville &amp; Madison County</title>'
            +(f'<link rel="canonical" href="{e(absolute(canonical[slug]))}">' if slug in canonical else '')+
            '<link rel="stylesheet" href="../../assets/editorial.css"><link rel="stylesheet" href="../../assets/directory-browse.css"><style>.pick-links{display:flex;flex-wrap:wrap;gap:.45rem 1rem;margin:1rem 0}.pick-links a{font-weight:700}.pick-faq{display:grid;gap:.55rem}.pick-faq summary{cursor:pointer;font-weight:740}.client-pick{border:2px solid #c49a6c}.pick-disclosure{border-bottom:1px solid #d4c1a8;padding-bottom:.55rem;font-weight:750}.directory-pick ul{padding-left:1.2rem}.directory-pick li+li{margin-top:.4rem}</style></head>'
            '<body><a class="skip" href="#main">Skip to content</a><header>Local guide</header><main id="main">'
            f'<section class="section band"><div class="wrap"><p class="kicker">{e(kicker)} · Huntsville &amp; Madison, Alabama</p><h1>{e(g["h1"])}</h1><p>{e(g["lead"])}</p><a class="cta" href="#four-picks">{e(cta)}</a></div></section>'
            f'<section class="section wrap" id="four-picks"><h2>{e(g["intro"])}</h2><div class="grid two">{"".join(cards)}</div>{image}'
            f'<p class="note">{e(methodology)}</p>'
            f'<h2>Common questions</h2><div class="pick-faq">{faqs}</div>'
            f'<nav class="pick-links" aria-label="Related directory guides"><a href="../{e(parent)}/">{e(parent_label)}</a>'
            f'{related}'
            '<a href="../huntsville/">Huntsville directory</a><a href="../madison/">Madison directory</a></nav>'
            f'</section></main><footer class="wrap foot">All About Huntsville &amp; Madison County · {e(footer)}</footer></body></html>\n'
        )
        result[ROOT/dest]=apply_navigation(doc,dest)
    return result

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    data=json.loads((ROOT/"directory/editor-picks.json").read_text(encoding="utf-8"))
    for p,s in generate(data).items():
        if args.check:
            if not p.is_file() or p.read_text(encoding="utf-8")!=s:raise SystemExit("Outdated comparison: "+str(p.relative_to(ROOT)))
        else:
            p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s,encoding="utf-8")
    print(f'{len(data["guides"])} category guides; four distinct businesses per guide')
