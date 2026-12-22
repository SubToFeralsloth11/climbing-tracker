#!/usr/bin/env python3
"""Update the tracker and publish it.

track.py --now "text" [--start id]... [--done id]... [--log "text"]... [--shot path "caption"]...
"""
import argparse, datetime, json, pathlib, shutil, subprocess

ROOT = pathlib.Path(__file__).resolve().parent
STATUS = ROOT / "status.json"
p = argparse.ArgumentParser()
p.add_argument("--now")
p.add_argument("--start", action="append", default=[])
p.add_argument("--done", action="append", default=[])
p.add_argument("--log", action="append", default=[])
p.add_argument("--shot", action="append", nargs=2, default=[])
p.add_argument("--finished", action="store_true", help="turn the banner green; any other update turns it back")
p.add_argument("--clear-shots", action="store_true")
a = p.parse_args()

d = json.loads(STATUS.read_text())
t = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
d["updated"] = t
d["finished"] = a.finished
if a.now:
    d["now"] = a.now
tasks = {x["id"]: x for x in d["tasks"]}
for i in a.start:
    tasks[i]["state"] = "active"
for i in a.done:
    tasks[i]["state"] = "done"
for text in a.log:
    d["log"].insert(0, {"t": t, "text": text})
if a.clear_shots:
    d["shots"] = []
for src, caption in a.shot:
    (ROOT / "shots").mkdir(exist_ok=True)
    name = pathlib.Path(src).name
    shutil.copy(src, ROOT / "shots" / name)
    d["shots"] = [s for s in d["shots"] if s["src"].split("?")[0] != f"shots/{name}"]
    d["shots"].append({"src": f"shots/{name}?{int(datetime.datetime.now().timestamp())}", "caption": caption})
STATUS.write_text(json.dumps(d, indent=1))
git = lambda *c: subprocess.run(["git", "-C", str(ROOT), *c], check=True, capture_output=True)
git("add", "-A")
git("commit", "-m", (a.log or [a.now or "Update progress"])[0])
git("push", "origin", "main")
print("published", t)
