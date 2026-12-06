"""Fetch pinned source only. Never execute upstream code."""
import argparse, json, pathlib, subprocess, re, hashlib
def run(*args, cwd=None):
    return subprocess.check_output(args, cwd=cwd, text=True).strip()
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--tool", required=True)
    ap.add_argument("--out", required=True, type=pathlib.Path)
    a=ap.parse_args()
    tools=json.loads(pathlib.Path(__file__).with_name("tools.lock.json").read_text())["tools"]
    t=next((x for x in tools if x["id"]==a.tool),None)
    if not t: ap.error("choose "+", ".join(x["id"] for x in tools))
    if not re.fullmatch(r"[a-f0-9]{40}",t["commit"]): raise ValueError("bad pin")
    a.out.mkdir(parents=True,exist_ok=False)
    src=a.out/"source"; src.mkdir()
    run("git","init","-q",cwd=src)
    run("git","remote","add","origin",t["repo"],cwd=src)
    run("git","fetch","--depth=1","origin",t["commit"],cwd=src)
    run("git","checkout","--detach","FETCH_HEAD",cwd=src)
    assert run("git","rev-parse","HEAD",cwd=src)==t["commit"]
    archive=(a.out/"source.tar.gz").resolve()
    subprocess.run(["git","archive","--format=tar.gz","-o",str(archive),"HEAD"],cwd=src,check=True)
    digest=hashlib.file_digest(archive.open("rb"),"sha256").hexdigest()
    (a.out/"receipt.json").write_text(json.dumps({**t,"archive_sha256":digest,"status":"source-only; not executed or runtime-tested"},indent=2)+"\n")
if __name__=="__main__": main()
