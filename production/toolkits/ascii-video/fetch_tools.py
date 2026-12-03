#!/usr/bin/env python3
"""Fetch exact upstream source commits, without running upstream code."""
import argparse, hashlib, json, pathlib, re, shutil, subprocess, tempfile

LOCK = pathlib.Path(__file__).with_name("tools.lock.json")

def git(*args):
    return subprocess.check_output(["git", *map(str,args)], text=True).strip()

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=pathlib.Path, required=True)
    p.add_argument("--tool", action="append", help="Select tool ID(s); default all licensed tools")
    a = p.parse_args()
    tools = json.loads(LOCK.read_text())["tools"]
    ids = set(a.tool or [t["id"] for t in tools if t["download"]])
    if not ids or ids - {t["id"] for t in tools if t["download"]}:
        p.error("Unknown or licence-blocked tool requested")
    a.out.mkdir(parents=True, exist_ok=True)
    report = []
    for t in tools:
        if t["id"] not in ids: continue
        assert re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",t["repo"])
        assert re.fullmatch(r"[0-9a-f]{40}",t["sha"])
        dest = a.out / t["id"]
        archive = a.out / (t["id"] + ".tar.gz")
        if dest.exists() or archive.exists():
            raise SystemExit(f"Refusing to overwrite {dest} or {archive}; select a fresh output directory")
        with tempfile.TemporaryDirectory() as tmp:
            checkout = pathlib.Path(tmp) / "checkout"
            git("init","--quiet",checkout)
            git("-C",checkout,"remote","add","origin","https://github.com/"+t["repo"]+".git")
            git("-C",checkout,"fetch","--depth=1","origin",t["sha"])
            actual = git("-C",checkout,"rev-parse","FETCH_HEAD")
            if actual != t["sha"]: raise RuntimeError("Commit mismatch")
            subprocess.run(["git","-C",str(checkout),"archive","--format=tar.gz","--output="+str(archive.resolve()),actual],check=True)
            # Checkout source for local agent use; no dependency install, hooks or scripts.
            git("-C",checkout,"-c","core.hooksPath=/dev/null","checkout","--detach",actual)
            shutil.copytree(checkout,dest,ignore=shutil.ignore_patterns(".git"),symlinks=True)
        report.append({**t,"archive":archive.name,"sha256":hashlib.file_digest(archive.open("rb"),"sha256").hexdigest()})
        print(t["id"],actual,flush=True)
    (a.out / "manifest.json").write_text(json.dumps(report,indent=2)+"\n")
if __name__ == "__main__":
    main()
