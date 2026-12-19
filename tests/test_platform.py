import pathlib
import json, re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
html = (ROOT / "index.html").read_text(encoding="utf-8")
fails = []
def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond: fails.append(name)

check("title", "續學橋 CertPath Hub" in html)
check("no ads", "adsense" not in html.lower() and "廣告示範" not in html)
check("az/ccna links", "az802-interactive-academy" in html and "ccna-interactive-academy" in html)
check("both pages live note", "均已開通" in html and "404" not in html)
check("version 1.1.0", 'VERSION="1.1.0"' in html)
check("pack library 12", html.count("-demo\"") + html.count("blank-template") >= 12)
check("retired ai900 note", "AI-901" in html and "AI-103" in html)
check("catalog >=16", html.count('official:"https://') >= 16)
check("manifest+sw", (ROOT/"manifest.webmanifest").exists() and (ROOT/"sw.js").exists())
check("icons", all((ROOT/f).exists() for f in ["icon.svg","icon-192.png","icon-512.png"]))
json.loads((ROOT/"manifest.webmanifest").read_text())
json.loads((ROOT/"samples/sample-pack.json").read_text())
check("json files valid", True)

# JS syntax + logic via node with DOM stubs
js = re.search(r"<script>(.*)</script>", html, re.S).group(1)
stub = """
const store={};global.localStorage={getItem:k=>store[k]||null,setItem:(k,v)=>store[k]=v};
global.sessionStorage=global.localStorage;
global.document={querySelector:()=>({style:{},classList:{toggle(){}},set textContent(v){},set innerHTML(v){},value:"",hidden:false}),
 querySelectorAll:()=>[],documentElement:{},body:{className:""},createElement:()=>({click(){}})};
global.matchMedia=()=>({matches:false});global.navigator={};global.location={protocol:"file:"};
global.window={scrollTo(){}};global.speechSynthesis={cancel(){},speak(){}};global.SpeechSynthesisUtterance=function(){};
"""
# cut init tail that touches DOM heavily
js_core = js.split("load();")[0]
logic = """
load();
const assert=(n,c)=>{console.log((c?"PASS ":"FAIL ")+n);if(!c)process.exitCode=1};
let calc=planCalc({certId:"ai901",examDate:addDays(todayStr(),60),dailyMin:60,base:1,studyDaysPerWeek:5,created:todayStr(),doneMin:0},todayStr());
assert("pacing perDay>0",calc.perDay>0&&calc.daysLeft===60);
assert("milestones 5",calc.milestones.length===5);
let tight=planCalc({certId:"ccna",examDate:addDays(todayStr(),7),dailyMin:30,base:0,studyDaysPerWeek:5,created:todayStr(),doneMin:0},todayStr());
assert("too tight flagged",tight.tooTight===true);
assert("interval 1/3/7/14",nextInterval(0,true).days===3&&nextInterval(1,true).days===7&&nextInterval(2,true).days===14&&nextInterval(2,false).days===1);
S.aiSlots=[{provider:"groq",base:"x",model:"y",key:"SECRETKEY123"}];
assert("export excludes key",!JSON.stringify(exportData()).includes("SECRETKEY123"));
assert("guess provider",guessProvider("gsk_abc")==="groq"&&guessProvider("sk-or-x")==="openrouter"&&guessProvider("AIzaX")==="gemini");
assert("readiness 0-100",readiness()>=0&&readiness()<=100);
assert("sample questions valid",SAMPLE_PACK.questions.every(q=>q.answer>=0&&q.answer<q.options.length));
assert("i18n parity",JSON.stringify(Object.keys(I18N["zh-Hant"]).sort())===JSON.stringify(Object.keys(I18N["zh-Hans"]).sort())&&JSON.stringify(Object.keys(I18N["zh-Hant"]).sort())===JSON.stringify(Object.keys(I18N.en).sort()));
assert("i18n >=80",Object.keys(I18N.en).length>=80);
assert("certs official https",CERTS.every(c=>c.official.startsWith("https://")));
// --- v1.1.0: migration from v1.0.0 state ---
let old={settings:{lang:"en",mode:"advanced"},plans:[{id:"p1",certId:"az802",examDate:"2027-01-01",dailyMin:60,base:1,studyDaysPerWeek:5,created:"2026-12-19",doneMin:120}],
 doneDates:["2026-12-19"],cardState:{"0:x":{level:2,due:"2026-12-26"}},mistakes:[{q:"q"}],mockResults:[{pct:80,date:"2026-12-19"}],packs:[],aiSlots:[]};
let mig=migrateState(JSON.parse(JSON.stringify(old)));
assert("migration keeps plans/progress",mig.plans.length===1&&mig.plans[0].doneMin===120&&mig.mockResults[0].pct===80&&mig.settings.lang==="en");
assert("migration adds dailyLog/snapshots",typeof mig.dailyLog==="object"&&Array.isArray(mig.snapshots)&&mig.stateVersion===2);
// --- CertAnvil schema 1.1 synthetic pack: five question types ---
let ca={schemaVersion:"1.1",id:"demo",name:"Demo",certification:{name:"Demo Cert"},toolbox:{mindset:["x"]},
 examFormat:{durationMinutes:90,questionTypes:["single","multi","yesno","case","ordering"]},
 mockExams:[{id:"m1",title:"Mock",count:5}],
 flashcards:[{front:"F1",back:"B1"}],
 modules:[{id:"m1",title:"Mod 1",terms:[{zh:"子網",en:"Subnet",note:"n"}],
  cards:[{front:"F2",back:"B2"}],
  questions:[
   {id:"q1",q:"single?",options:["a","b"],answer:0},
   {id:"q2",q:"multi?",options:["a","b","c"],answer:[0,2],type:"multi"},
   {id:"q3",q:"yesno?",options:["Yes","No"],answer:0,type:"yesno"},
   {id:"q4",q:"case?",options:["a","b"],answer:1,type:"case",scenario:"HK office"},
   {id:"q5",q:"order?",options:["a","b","c"],answer:[2,0,1],type:"ordering"}],
  tabs:{quiz:{questions:[{id:"q1",q:"dup",options:["a","b"],answer:0}]},theory:{keyPoints:["k"]}}}]};
let np=normalizePack(ca);
assert("certanvil import counts",np.modules.length===1&&np.questions.length===5&&np.flashcards.length===3);
assert("certanvil five types",JSON.stringify(np.questions.map(q=>q.type))===JSON.stringify(["single","multi","yesno","case","ordering"]));
assert("certanvil ignored listed",np.ignored.includes("toolbox")&&np.ignored.includes("modules.tabs.theory"));
assert("certanvil examFormat kept",np.examFormat.durationMinutes===90&&np.mockExams.length===1);
let bad=false;try{normalizePack({schemaVersion:"2.0",id:"x",name:"x",certification:{name:"x"},modules:[{id:"m",title:"t"}]})}catch(e){bad=true}
assert("schema 2.0 rejected honestly",bad);
let legacy=normalizePack({name:"L",flashcards:[{front:"a",back:"b"}],questions:[{q:"?",options:["a","b"],answer:0}]});
assert("legacy pack still imports",legacy.source==="legacy"&&legacy.flashcards.length===1);
let exp=toCertAnvilPack();
assert("export certanvil format",exp.schemaVersion==="1.1"&&exp.modules[0].questions.length>=6&&exp.flashcards.length>=6);
// --- Anki ---
S.mistakes=[{q:"錯題\\t一",explain:"解釋\\n第二行"}];
let tsv=ankiExport([{front:"正面\\tX",back:"背面\\nY<z>"}],"My Deck","tag1 tag2",true);
let tlines=tsv.trim().split("\\n");
assert("anki headers",tlines[0]==="#separator:tab"&&tlines[1]==="#html:true"&&tlines[2]==="#tags column:3"&&tlines[3]==="#deck column:4");
assert("anki rows 4 cols",tlines.slice(4).every(l=>l.split("\\t").length===4)&&tlines.length===6);
assert("anki escaping",tsv.includes("正面 X")&&tsv.includes("背面<br>Y&lt;z&gt;")&&!tsv.includes("錯題\\t一"));
let parsed=parseAnkiTsv(tsv);
assert("anki roundtrip",parsed.length===2&&parsed[0].front==="正面 X"&&parsed[0].back.includes("背面"));
// --- weekly report ---
S.dailyLog={};S.snapshots=[{date:addDays(todayStr(),-10),readiness:40}];S.plans=[];
let ws=weekStart(todayStr());
S.dailyLog[ws]={minutes:45,reviews:3,cleared:1,mocks:[80]};
S.dailyLog[addDays(ws,1)]={minutes:30,reviews:2,cleared:0,mocks:[100]};
let wr=weeklyReport(todayStr());
assert("weekly sums",wr.minutes===75&&wr.days===2&&wr.reviews===5&&wr.cleared===1&&wr.mockAvg===90);
assert("weekly readiness change",wr.hasHistory===true&&wr.readinessChange===wr.readiness-40);
S.dailyLog={};S.snapshots=[];
let wr0=weeklyReport(todayStr());
assert("weekly empty honest",wr0.hasData===false&&wr0.minutes===0&&wr0.hasHistory===false&&wr0.mockAvg===null);
assert("weekly markdown",weeklyReportMarkdown(todayStr()).includes("CertPath Hub v1.1.0"));
logActivity(25);logActivity(0,"review");
assert("logActivity records",S.dailyLog[todayStr()].minutes===25&&S.dailyLog[todayStr()].reviews===1&&S.snapshots.length===1);
assert("pack library counts shape",PACK_LIBRARY.length===12&&PACK_LIBRARY.every(p=>p.modules>0&&p.questions>0&&p.cards>0));

"""
p = subprocess.run(["node","-e",stub+js_core+logic],capture_output=True,text=True)
print(p.stdout); print(p.stderr, file=sys.stderr)
check("node logic", p.returncode == 0)


# Real CertAnvil samples (local only; skipped in CI where sibling repo absent)
ca_dir = ROOT.parent / "CertAnvilStudio-repo" / "samples"
if ca_dir.exists():
    import glob as _glob
    lib = {p["id"]: p for p in json.loads(re.search(r"const PACK_LIBRARY=(\[.*?\]);", html, re.S).group(1))}
    ok = True
    for f in sorted(_glob.glob(str(ca_dir / "*.pack.json"))):
        d = json.loads(pathlib.Path(f).read_text()) if False else json.loads(open(f).read())
        ids=set(); q=0
        for m in d["modules"]:
            for qu in m.get("questions",[])+m.get("tabs",{}).get("quiz",{}).get("questions",[]):
                if qu.get("id") not in ids: ids.add(qu.get("id")); q+=1
        cards={(c["front"],c["back"]) for m in d["modules"] for c in m.get("cards",[])} | {(c["front"],c["back"]) for c in d.get("flashcards",[])}
        e=lib.get(d["id"])
        if not e or e["modules"]!=len(d["modules"]) or e["questions"]!=q:
            ok=False; print("library mismatch", d["id"], e, len(d["modules"]), q)
    check("pack library counts match real samples (modules/questions)", ok)
    # import 3 real packs through the JS converter
    picks=["ccna-demo","az802-demo","azure-ai-demo"]
    payload={pid: json.loads((ca_dir/f"{pid}.pack.json").read_text()) for pid in picks}
    code = stub+js_core+"""
const packs=%s;
const assert2=(n,c)=>{console.log((c?"PASS ":"FAIL ")+n);if(!c)process.exitCode=1};
for(const [pid,raw] of Object.entries(packs)){
  const np=normalizePack(raw);
  assert2("real import "+pid, np.source==="certanvil"&&np.questions.length>0&&np.flashcards.length>0&&np.modules.length>0);
  console.log("  "+pid+": modules="+np.modules.length+" questions="+np.questions.length+" cards="+np.flashcards.length+" ignored="+np.ignored.join(","));
}
""" % json.dumps(payload)
    tmp=ROOT/"dist"/"_ca_test.js"; tmp.parent.mkdir(exist_ok=True); tmp.write_text(code)
    p2=subprocess.run(["node",str(tmp)],capture_output=True,text=True); tmp.unlink(missing_ok=True)
    print(p2.stdout); print(p2.stderr,file=sys.stderr)
    check("real CertAnvil packs import (3)", p2.returncode==0)
else:
    print("SKIP real CertAnvil samples (sibling repo absent)")

# secret scan
bad = re.findall(r"(sk-[A-Za-z0-9]{20,}|gsk_[A-Za-z0-9]{20,}|AIza[A-Za-z0-9_-]{20,}|ghp_[A-Za-z0-9]{20,})", html)
check("no embedded secrets", not bad)
print(f"\n{'ALL PASS' if not fails else 'FAILURES: '+str(fails)}")
sys.exit(1 if fails else 0)
