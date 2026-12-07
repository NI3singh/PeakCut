"""The "new version" notice: the version here is read from .git, GitHub is asked what is newer (a stand-in here,
so nothing leaves this machine), and only the owner is told."""
import json, os, subprocess, sys, tempfile
from pathlib import Path
os.environ["PEAKCUT_DATA"] = tempfile.mkdtemp(prefix="pc-upd-")
os.environ.update(PEAKCUT_UPDATE_CHECK="1", DATABASE_URL="", PEAKCUT_ACCOUNTS="0", PEAKCUT_PUBLIC_URL="http://127.0.0.1:8765", PEAKCUT_AI_KEY="", PEAKCUT_AI_MODELS="")
sys.path.insert(0, ".")
from fastapi.testclient import TestClient
from studio import config, db, server, updates
db.init()
fails = []
def check(n, got, want=True):
    ok = want(got) if callable(want) else got == want
    print(("PASS " if ok else "FAIL ") + n + ("" if ok else f"   got {got!r}")); ok or fails.append(n)

# ---- which version is running: straight from .git, in each of the ways git keeps it
real_root = config.ROOT
fake = Path(tempfile.mkdtemp(prefix="pc-git-"))
config.ROOT = fake
check("no .git (a downloaded zip): the version is unknown", updates.current(), "")
(fake / ".git" / "refs" / "heads").mkdir(parents=True)
(fake / ".git" / "HEAD").write_text("ref: refs/heads/main\n")
(fake / ".git" / "refs" / "heads" / "main").write_text("a" * 40 + "\n")
check("the branch's commit is read", updates.current(), "a" * 40)
(fake / ".git" / "refs" / "heads" / "main").unlink()
(fake / ".git" / "packed-refs").write_text("# pack-refs with: peeled\n" + "b" * 40 + " refs/heads/main\n")
check("...also when git has packed it away", updates.current(), "b" * 40)
(fake / ".git" / "HEAD").write_text("c" * 40 + "\n")
check("...and on a single commit", updates.current(), "c" * 40)
config.ROOT = real_root
check("this folder's own version is found", len(updates.current()), 40)

# ---- asking GitHub: one small question a minute, and the list of changes only when something is new
class R:
    def __init__(self, code, data=None, content=b""):
        self.status_code, self._d, self.content = code, data, content
    def json(self):
        return self._d
asked = []
gh = {"top": "", "refs_code": 200, "compare": None}
def refs(sha):
    return (b"001e# service=git-upload-pack\n0000015b" + sha.encode() + b" HEAD\x00multi_ack thin-pack\n003f"
            + sha.encode() + b" refs/heads/main\n0000")
def fake_get(url, timeout=None, headers=None, params=None):
    asked.append(url)
    if url.endswith("/info/refs"):
        return R(gh["refs_code"], content=refs(gh["top"]) if gh["top"] else b"")
    return gh["compare"] or R(403, {"message": "rate limit"})
updates.httpx.get = fake_get
here = updates.RUNNING
check("the version PeakCut started on is remembered", len(here), 40)
NEWER, NEWEST = "1" * 40, "2" * 40
two = R(200, {"ahead_by": 2, "commits": [
    {"sha": "aaaaaaa1", "commit": {"message": "Connect TikTok in one click\n\nlong text", "committer": {"date": "2026-11-15T10:00:00Z"}}},
    {"sha": NEWER, "commit": {"message": "Captions always in English", "committer": {"date": "2026-11-16T10:00:00Z"}}}]})

gh.update(top=here)
check("up to date: no notice", updates.check(force=True), None)
check("...and only the one small question was asked", [u.split("/")[-1] for u in asked], ["refs"])
check("it goes to the address git itself uses, not the API", asked[0], f"https://github.com/{updates.REPO}.git/info/refs")

asked.clear(); gh.update(top=NEWER, compare=two)
got = updates.check(force=True)
check("a new commit is noticed while PeakCut is running, with no restart", (got["behind"], got["latest"], got["current"], got["restart"]), (2, "1111111", here[:7], False))
check("newest change first, one line each, with its date", [(n["title"], n["date"]) for n in got["notes"]],
      [("Captions always in English", "2026-11-16"), ("Connect TikTok in one click", "2026-11-15")])
asked.clear()
for _ in range(5):
    updates.check(force=True)
check("the list of changes is asked for once per new commit, not every minute", sum("api.github.com" in u for u in asked), 0)
check("a look inside the same minute asks nothing at all", (asked.clear(), updates.check(), len(asked))[1:], (got, 0))

asked.clear(); gh.update(top=NEWEST, compare=None)
got = updates.check(force=True)
check("when the API will not say what changed, the notice still shows", (got["latest"], got["behind"], got["notes"]), ("2222222", None, []))

real_current = updates.current
updates.current = lambda: NEWEST                      # git pull was run: the folder has the new files
gh.update(compare=two)
updates._state["notes"] = None
got = updates.check(force=True)
check("after git pull, the notice asks for a restart instead", got["restart"], True)
updates.current = real_current

gh.update(compare=R(200, {"ahead_by": 0, "commits": []}), top="3" * 40)
check("a copy with its own newer commits is not told to update", updates.check(force=True), None)
gh.update(refs_code=404, top=NEWER)
check("a private or unknown repository: no notice, no error", updates.check(force=True), None)
gh.update(refs_code=200, top=NEWER, compare=two)
shown = updates.check(force=True)
def boom(*a, **k):
    raise OSError("offline")
updates.httpx.get = boom
check("offline for a moment: the notice stays, no error", updates.check(force=True), shown)

updates.httpx.get = fake_get
real_included = updates._included
updates._included = lambda commit: commit == NEWER
check("an upstream commit already merged into a fork is not offered again", updates.check(force=True), None)
updates.current = lambda: "4" * 40
got = updates.check(force=True)
check("a merged update still asks for the restart it needs", (got["latest"], got["restart"]), ("4444444", True))
updates.current = real_current
updates._included = real_included
shown = updates.check(force=True)

# ---- only the owner is told
updates.httpx.get = fake_get
c = TestClient(server.app, base_url="http://127.0.0.1:8765")
st = c.get("/api/status").json()
check("the owner's dashboard gets the notice", (st["update"] or {}).get("behind"), 2)
updates.ON = False
check("PEAKCUT_UPDATE_CHECK=0: never asks, never tells", (updates.check(force=True), c.get("/api/status").json()["update"]), (None, None))

# ---- installing into a fork: fetch where the check looked, keep fork changes, and leave conflicts untouched
git_sandbox = Path(tempfile.mkdtemp(prefix="pc-update-git-"))
upstream = git_sandbox / "upstream"
fork = git_sandbox / "fork"
upstream.mkdir()

def run_git(folder, *args):
    result = subprocess.run(["git", *args], cwd=folder, capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError(result.stderr or result.stdout)
    return result.stdout.strip()

run_git(upstream, "init", "-b", "main")
run_git(upstream, "config", "user.name", "Update test")
run_git(upstream, "config", "user.email", "update-test@localhost")
(upstream / "base.txt").write_text("base\n")
(upstream / "shared.txt").write_text("base\n")
run_git(upstream, "add", ".")
run_git(upstream, "commit", "-m", "Base")
subprocess.run(["git", "clone", str(upstream), str(fork)], capture_output=True, check=True)
run_git(fork, "config", "user.name", "Fork test")
run_git(fork, "config", "user.email", "fork-test@localhost")
(fork / "custom.txt").write_text("custom\n")
run_git(fork, "add", "custom.txt")
run_git(fork, "commit", "-m", "Custom fork change")
custom = run_git(fork, "rev-parse", "HEAD")
(upstream / "upstream.txt").write_text("upstream\n")
run_git(upstream, "add", "upstream.txt")
run_git(upstream, "commit", "-m", "New upstream change")

real_running = updates.RUNNING
real_repo_url = updates._repo_url
real_starts_ok = updates._starts_ok
try:
    config.ROOT = fork
    updates.RUNNING = custom
    updates._repo_url = lambda: str(upstream)
    updates._starts_ok = lambda: None
    check("a new upstream version merges into a fork", updates._download(), True)
    merged = run_git(fork, "rev-parse", "HEAD")
    check("the merge keeps both the fork and upstream files",
          ((fork / "custom.txt").read_text(), (fork / "upstream.txt").read_text()), ("custom\n", "upstream\n"))
    updates.RUNNING = merged
    check("an already merged upstream version is a no-op", updates._download(), False)

    (fork / "shared.txt").write_text("fork\n")
    run_git(fork, "add", "shared.txt")
    run_git(fork, "commit", "-m", "Fork edits shared file")
    before_conflict = run_git(fork, "rev-parse", "HEAD")
    updates.RUNNING = before_conflict
    (upstream / "shared.txt").write_text("upstream\n")
    run_git(upstream, "add", "shared.txt")
    run_git(upstream, "commit", "-m", "Upstream edits shared file")
    try:
        updates._download()
        conflict_failed_cleanly = False
    except RuntimeError:
        conflict_failed_cleanly = True
    check("a conflicting upstream version reports the conflict", conflict_failed_cleanly, True)
    check("the conflict is aborted with the fork's work intact",
          (run_git(fork, "rev-parse", "HEAD"), (fork / "shared.txt").read_text(), (fork / "MERGE_HEAD").exists()),
          (before_conflict, "fork\n", False))
finally:
    config.ROOT = real_root
    updates.RUNNING = real_running
    updates._repo_url = real_repo_url
    updates._starts_ok = real_starts_ok

print("ALL PASSED" if not fails else f"{len(fails)} failed")
import shutil; db.engine.dispose(); shutil.rmtree(os.environ["PEAKCUT_DATA"], ignore_errors=True); shutil.rmtree(fake, ignore_errors=True)
shutil.rmtree(git_sandbox, ignore_errors=True)
sys.exit(1 if fails else 0)
