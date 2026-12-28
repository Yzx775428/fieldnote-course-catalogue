#!/usr/bin/env python3
"""Verify the standalone Fieldnote deliverables with Python's standard library."""
import argparse, collections, csv, hashlib, json, re, struct, sys
from html.parser import HTMLParser
from pathlib import Path
from xml.etree import ElementTree as ET

root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser();parser.add_argument("--pre-manifest",action="store_true")
opts=parser.parse_args()
rows=[]
def check(id,label,fn):
    try:
        actual=fn();rows.append({"id":id,"label":label,"passed":bool(actual),"actual":actual})
    except Exception as err:
        rows.append({"id":id,"label":label,"passed":False,"error":str(err)})
def read(rel):return (root/rel).read_text(encoding="utf-8")
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
data=json.loads(read("assets/course-data.json"))
ids=["type","water","grid","color","light","state"]
def rubric_rows():
    with (root/"rubric.csv").open(encoding="utf-8",newline="") as fh:return list(csv.DictReader(fh))
def structure():
    required=["README.md","brief.md","assets/inputs.md","assets/design-reference.svg","assets/course-data.json",
       "index.html","reference/index.html","reference/style.css","reference/app.js","reference/course-data.js","reference/README.md",
       "rubric.csv","licenses.md","tests/README.md","tests/verify-source.py","tests/browser-results.json","CHANGELOG.md","tests/scrollbar-results.json","tests/scrollbar-hover.json","tests/scrollbar-source-parity.json"]
    return all((root/p).is_file() and (root/p).stat().st_size>0 for p in required) and len(rubric_rows())==16
def dataset():
    match=re.search(r"window\.FIELDNOTE_COURSES\s*=\s*(\[.*\]);\s*$",read("reference/course-data.js"),re.S)
    if not match or json.loads(match[1])!=data:return False
    if [c["id"] for c in data]!=ids or collections.Counter(c["topic"] for c in data)!={"Science":2,"Design":2,"Code":2}:return False
    if any(len(c["chapters"])!=3 or sum(ch["minutes"] for ch in c["chapters"])!=int(c["duration"].split()[0]) for c in data):return False
    if len({ch["id"] for c in data for ch in c["chapters"]})!=18:return False
    if [c["title"] for c in data[:3]]!=["The shape of type","Water in motion","A grid that adapts"]:return False
    return all(c["alt"] and all(ch["title"] and ch["note"] and ch["practice"] for ch in c["chapters"]) for c in data)
def svg_art():
    art=list((root/"assets/art").glob("*.svg"))
    if {p.name for p in art}!={c["art"] for c in data}|{"mark.svg"}:return False
    allsvg=art+[root/"assets/design-reference.svg"]
    if len({digest(p) for p in allsvg})!=8:return False
    for p in allsvg:
        doc=ET.parse(p).getroot()
        for node in doc.iter():
            if node.tag.split("}")[-1] in {"script","iframe","object","foreignObject","image"}:return False
            for attr,value in node.attrib.items():
                if attr.split("}")[-1]=="href" and not value.startswith("#"):return False
    return True
class Parser(HTMLParser):
    def __init__(self):super().__init__();self.targets=[]
    def handle_starttag(self,tag,attributes):
        for key,value in attributes:
            if key in {"src","href"} and value and not value.startswith("#"):self.targets.append(value)
def offline_source():
    for rel in ["index.html","reference/index.html"]:
        p=Parser();p.feed(read(rel));base=(root/rel).parent
        for target in p.targets:
            if ":" in target or target.startswith("/"):return False
            target_path=(base/target).resolve()
            if not target_path.is_relative_to(root) or not target_path.is_file():return False
    if 'content="0;url=reference/index.html"' not in read("index.html"):return False
    payload="\n".join(read(f) for f in ["reference/style.css","reference/app.js","reference/course-data.js"])
    payload=payload.replace("http://www.w3.org/2000/svg","")
    return not re.search(r"(?:https?|wss?)://|\b(?:fetch|XMLHttpRequest|sendBeacon)\s*\(|@import",payload)
def contrast():
    def lum(hexstr):
        a=[int(hexstr[i:i+2],16)/255 for i in [0,2,4]]
        return sum(k*(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v,k in zip(a,[.2126,.7152,.0722]))
    refs=[("ink on paper","1e344d","f4f4ef"),("muted on paper","566777","f4f4ef"),
      ("body on card","566777","fffefa"),("topic on white","2d5482","fffefa"),
      ("blue button on pale","244e78","e8eff4"),("active filter white","fffefa","2d5482"),
      ("fieldbook secondary label","c1cde0","233e60"),("fieldbook heading","fffefa","233e60")]
    r={}
    for label,a,b in refs:
        aa,bb=sorted([lum(a),lum(b)])
        r[label]=round((bb+.05)/(aa+.05),2)
    assert min(r.values())>=4.5,r
    return r
def browser_results():
    log=json.loads(read("tests/browser-results.json"))
    wanted={(1280,900,False),(768,900,False),(390,844,True)}
    view={(r["viewport"]["w"],r["viewport"]["h"],r["viewport"]["mobile"]) for r in log["results"]}
    allrows=[a for v in log["results"] for a in v["checks"]]
    present={a["id"] for a in allrows}
    for line in rubric_rows():
        for required in line["check_ids"].split(";"):
            if required.startswith("S"):continue
            if required not in present:return False
    return view==wanted and log["total"]==log["passed"]==129 and len(allrows)==129 and all(
     len(v["checks"])==43 and not v["errors"] and not v["externalRequests"] and all(a["passed"] for a in v["checks"]) for v in log["results"])
def screenshot_evidence():
    expected=set()
    for w,h in [(1280,900),(768,900),(390,844)]:
        for kind in ["home","full","course","empty","one-complete","persisted"]:
            name=f"{kind}-{w}x{h}.png";expected.add(name)
            img=(root/"screenshots"/name).read_bytes()
            if img[:8]!=b"\x89PNG\r\n\x1a\n" or len(img)<1024:return False
            width,height=struct.unpack(">II",img[16:24])
            if width!=w or (height<=h if kind=="full" else height!=h):return False
    return {p.name for p in (root/"screenshots").glob("*.png")}==expected
def provenance():
    text=read("licenses.md")
    return all(x in text for x in ["AI training","evaluation","adaptation","原创","第三方","course-data.json","type.svg","mark.svg","SVG","Edge 159.0.4402.78"])
def themed_scrollbar():
    log=json.loads(read("tests/scrollbar-results.json"))
    if log["total"]!=32 or log["passed"]!=32:return False
    wanted={(1280,900,False),(768,900,False),(390,844,True)}
    if {(v["viewport"]["w"],v["viewport"]["h"],v["viewport"]["mobile"]) for v in log["results"]}!=wanted:return False
    if any(len(v["checks"])!=(8 if v["viewport"]["mobile"] else 12) or any(not c["passed"] for c in v["checks"]) for v in log["results"]):return False
    hover=json.loads(read("tests/scrollbar-hover.json"))
    if not all(hover[k]["hover"]>0 and hover[k]["track"]>0 for k in ["page","dialog"]):return False
    parity=json.loads(read("tests/scrollbar-source-parity.json"))
    if parity["only_scrollbar_block_changed"] is not True or parity["changed_source_files"]!=["reference/style.css"] or parity["candidate_style_sha256"]!=digest(root/"reference/style.css"):return False
    names=[f"scrollbar-{kind}-{w}x{h}.png" for w,h in [(1280,900),(768,900),(390,844)] for kind in ["page","dialog"]]+[f"scrollbar-hover-{k}-1280x900.png" for k in ["page","dialog"]]+[f"compare-{a}-{b}-1280x900.png" for a in ["before","after"] for b in ["page","dialog"]]+["scrollbar-comparison.png"]
    directory=root/"screenshots/scrollbar"
    if {p.name for p in directory.glob("*.png")}!=set(names):return False
    for name in names:
        raw=(directory/name).read_bytes()
        if raw[:8]!=b"\x89PNG\r\n\x1a\n":return False
        w,h=struct.unpack(">II",raw[16:24])
        m=re.search(r"(\d+)x(\d+)\.png$",name)
        expected=tuple(map(int,m.groups())) if m else (1160,1060)
        if (w,h)!=expected:return False
    return True

def manifest():
    mapped={}
    for line in read("SHA256SUMS.txt").splitlines():
        sha,name=line.split("  ",1)
        if not re.fullmatch("[a-f0-9]{64}",sha) or name in mapped:return False
        mapped[name]=sha
    files={p.relative_to(root).as_posix():digest(p) for p in root.rglob("*") if p.is_file() and p.name!="SHA256SUMS.txt"}
    return mapped==files and all(r["result"]=="PASS" for r in rubric_rows()) and (root/"tests/static-results.json").is_file()

check("S01","Four parts, run files, test and rights documents",structure)
check("S02","Exactly six synthetic courses, 18 chapters, matching input and JS",dataset)
check("S03","Seven unique original SVG assets and design reference use local vector XML",svg_art)
check("S04","Root entry, local references and no network methods or remote assets",offline_source)
check("S05","Eight core text/background contrast pairs at least 4.5:1",contrast)
check("S06","Real browser results 129/129; all check identifiers present and zero errors/outbound",browser_results)
check("S07","Eighteen real PNG screenshots at exact viewports",screenshot_evidence)
check("S08","New work provenance and approved AI training/evaluation/adaptation scope",provenance)
check("S10","32 native scrollbar checks, hover pixels, source parity and visual comparisons",themed_scrollbar)
if not opts.pre_manifest:check("S09","Complete final file hashes and all sixteen rubric rows PASS",manifest)
result={"total":len(rows),"passed":sum(x["passed"] for x in rows),"results":rows}
print(json.dumps(result,ensure_ascii=True,indent=2))
sys.exit(0 if result["total"]==result["passed"] else 1)

