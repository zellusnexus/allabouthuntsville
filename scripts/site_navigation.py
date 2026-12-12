"""Apply a single static site menu with relative links at any page depth."""
import argparse
import html
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[1]
DESTINATIONS=(("","Home"),("directory","Directory"),("events","Events"),("guides","Guides"),("resources","Resources"),("search","Search"),("contribute","Contribute"))
# Keyword-led business pages live in their own URL trees but belong to the Directory menu item.
ALIASES={"business":"directory","food":"directory"}
HEADER=re.compile(r"<header\b[^>]*>[\s\S]*?</header>")
CSS=re.compile(r'<link rel="stylesheet" href="[^"]*assets/site(?:-nav)?\.css" data-site-(?:nav|ui)>')
FOOTER=re.compile(r"<footer\b[^>]*>[\s\S]*?</footer>")
FOOTER_LINKS=(("directory","Directory"),("events","Events"),("guides","Guides"),("resources","Resources"),("search","Search"),("contribute","Suggest a correction"))

def site_footer(pre):
    links="".join(f'<li><a href="{pre}{slug}/">{label}</a></li>' for slug,label in FOOTER_LINKS)
    return ('<footer class="site-footer"><div class="site-nav-inner site-footer-inner">'
            '<p><strong>All About Huntsville &amp; Madison County</strong>'
            'An independent local guide to events, places and services. Every listing links to its official source.</p>'
            f'<nav aria-label="Footer"><ul>{links}</ul></nav></div>'
            '<div class="site-footer-base"><div class="site-nav-inner">Hours, dates and prices change. Confirm with the official source before you go.</div></div></footer>')

def apply_navigation(body,path):
    path=Path(path)
    if path.name=="404.html":
        return body
    depth=len(path.parts)-1
    pre="../"*depth if depth else "./"
    section=path.parts[0] if depth else ""
    alias=section in ALIASES
    section=ALIASES.get(section,section)
    links=[]
    for slug,label in DESTINATIONS:
        href=pre+(slug+"/" if slug else "")
        current="" if section!=slug else ' aria-current="'+("page" if depth<=1 and not alias else "location")+'"'
        links.append(f'<li><a href="{href}"{current}>{label}</a></li>')
    line="".join(links)
    logo=f'<a class="site-brand" href="{pre}"><img src="{pre}assets/logo.png" width="1780" height="679" alt="All About Huntsville &amp; Madison County home"></a>'
    crumb=""
    if depth>1 and section in dict(DESTINATIONS) and not alias:
        crumb=(f'<nav class="site-breadcrumb" aria-label="Breadcrumb"><div class="site-nav-inner">'
               f'<a href="{pre}{section}/">Back to {html.escape(dict(DESTINATIONS)[section])}</a></div></nav>')
    head=(f'<header class="site-header"><div class="site-navbar site-nav-inner">{logo}'
          f'<nav class="site-desktop-nav" aria-label="Main menu"><ul>{line}</ul></nav>'
          '<details class="site-mobile-menu"><summary><span class="site-menu-icon" aria-hidden="true"></span>Menu</summary>'
          f'<nav aria-label="Main menu"><ul>{line}</ul></nav></details></div>{crumb}</header>')
    out,count=HEADER.subn(lambda _:head,body)
    if count!=1 or out.count("</head>")!=1:
        raise ValueError(f"Cannot apply standard header to {path}")
    foot=site_footer(pre)
    if len(FOOTER.findall(out))>1:
        raise ValueError(f"Cannot apply standard footer to {path}")
    out,count=FOOTER.subn(lambda _:foot,out)
    if not count:
        if out.count("</body>")!=1:
            raise ValueError(f"Cannot apply standard footer to {path}")
        out=out.replace("</body>",foot+"</body>")
    out=CSS.sub("",out)
    return out.replace("</head>",f'<link rel="stylesheet" href="{pre}assets/site.css" data-site-ui>'
                       f'<link rel="stylesheet" href="{pre}assets/site-nav.css" data-site-nav></head>')

def main():
    cli=argparse.ArgumentParser();cli.add_argument("--check",action="store_true");args=cli.parse_args()
    n=0
    for p in sorted(ROOT.rglob("index.html")):
        rel=p.relative_to(ROOT)
        if any(s.startswith(".") for s in rel.parts):continue
        original=p.read_text(encoding="utf-8")
        updated=apply_navigation(original,rel)
        if args.check:
            if updated!=original:raise SystemExit(f"Outdated shared menu: {rel}")
        elif updated!=original:
            p.write_text(updated,encoding="utf-8")
        n+=1
    print(f"{n} pages share the desktop and mobile menu")
if __name__=="__main__":
    main()
