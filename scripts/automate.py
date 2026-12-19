#!/usr/bin/env python3
"""一鍵流水線：測試 → 三語檢查 → 密鑰掃描 → 打包 zip → SHA-256 → manifest → 合併報告"""
import hashlib, json, re, subprocess, sys, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"; DIST.mkdir(exist_ok=True)
print("== 測試 ==")
r = subprocess.run([sys.executable, str(ROOT/"tests/test_platform.py")], text=True)
if r.returncode: print("測試失敗，中止打包"); sys.exit(1)
print("== 密鑰掃描 ==")
pat = re.compile(r"(sk-[A-Za-z0-9]{20,}|gsk_[A-Za-z0-9]{20,}|AIza[A-Za-z0-9_-]{20,}|ghp_[A-Za-z0-9]{20,}|-----BEGIN.*PRIVATE KEY)")
hits = []
for f in ROOT.rglob("*"):
    if f.is_file() and "dist" not in f.parts and "screenshots" not in f.parts and f.name not in {"automate.py","test_platform.py"} and f.suffix in {".html",".md",".js",".py",".json",".yml",".webmanifest",".svg"}:
        if pat.search(f.read_text(encoding="utf-8", errors="ignore")): hits.append(str(f))
print("密鑰掃描：" + ("乾淨" if not hits else f"發現 {hits}"))
if hits: sys.exit(1)
print("== 打包 ==")
files = [f for f in ROOT.rglob("*") if f.is_file() and not {"dist","screenshots",".git"} & set(f.parts)
         and f.suffix not in {".pyc"} and "__pycache__" not in f.parts]
zpath = DIST / "CertPathHub-v1.1.0.zip"
with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(files): z.write(f, f.relative_to(ROOT))
sha = hashlib.sha256(zpath.read_bytes()).hexdigest()
(DIST/"SHA256SUMS").write_text(f"{sha}  {zpath.name}\n")
manifest = {"name":"續學橋 CertPath Hub","version":"1.1.0","files":[str(f.relative_to(ROOT)) for f in sorted(files)],
            "zip":zpath.name,"sha256":sha}
(DIST/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
report = f"# 合併報告\n\n- 測試：全通過\n- 三語：繁/簡/英字串齊全（測試驗證）\n- 密鑰掃描：乾淨\n- 打包：{zpath.name}（{len(files)} 檔）\n- SHA-256：{sha}\n"
(DIST/"report.md").write_text(report)
print(report)
import shutil
dest = ROOT.parent / "your_files" / "CertPathHub"; dest.mkdir(parents=True, exist_ok=True)
shutil.copy(zpath, dest / zpath.name); print("已複製到", dest / zpath.name)
