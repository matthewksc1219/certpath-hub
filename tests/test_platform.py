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
check("404 honest note", "404" in html)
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
"""
p = subprocess.run(["node","-e",stub+js_core+logic],capture_output=True,text=True)
print(p.stdout); print(p.stderr, file=sys.stderr)
check("node logic", p.returncode == 0)

# secret scan
bad = re.findall(r"(sk-[A-Za-z0-9]{20,}|gsk_[A-Za-z0-9]{20,}|AIza[A-Za-z0-9_-]{20,}|ghp_[A-Za-z0-9]{20,})", html)
check("no embedded secrets", not bad)
print(f"\n{'ALL PASS' if not fails else 'FAILURES: '+str(fails)}")
sys.exit(1 if fails else 0)
