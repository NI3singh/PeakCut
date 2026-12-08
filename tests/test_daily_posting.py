"""The daily plan: ten untouched clips per account, newest videos first, spread before 5 pm and safely resumed."""
import os
import shutil
import sys
import tempfile
import time
from pathlib import Path
from unittest.mock import patch

os.environ["PEAKCUT_DATA"] = tempfile.mkdtemp(prefix="pc-daily-")
os.environ["DATABASE_URL"] = ""
sys.path.insert(0, ".")
from studio import accounts, auth, ctx, db, jobs, posting

db.init()
fails = []


def check(name, got, want=True):
    ok = want(got) if callable(want) else got == want
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"   got {got!r}"))
    if not ok:
        fails.append(name)


def at(days, hour, minute=0):
    lt = time.localtime(START + days * 86400)
    return time.mktime((lt.tm_year, lt.tm_mon, lt.tm_mday, hour, minute, 0, 0, 0, -1))


def plan(now, rebalance=False):
    with patch.object(posting.time, "time", return_value=now):
        return posting.plan_daily(rebalance=rebalance, now=now)


def posts_for(account_id, statuses=("scheduled",)):
    return sorted((p for p in posting._mine() if p["account"] == account_id and p["status"] in statuses),
                  key=lambda p: (p.get("due_at") or 0, p["id"]))


START = time.mktime((2026, 11, 20, 9, 0, 0, 0, 0, -1))
user, _ = auth._create("daily@example.com", "Daily", password_hash="x")
with ctx.as_user(user.id):
    accounts._put({"id": "acc_yt", "platform": "youtube", "name": "YouTube", "added": START})
    accounts._put({"id": "acc_ig", "platform": "instagram", "name": "Instagram", "added": START})
    job = jobs.create({"type": "file", "path": "", "name": "v.mp4"}, {}, enqueue=False)
    (Path(job["dir"]) / "clips").mkdir(parents=True, exist_ok=True)
    for index in range(25):
        job["clips"].append({"id": f"clip{index + 1:02d}", "status": "done", "file": f"clip{index + 1:02d}.mp4",
                             "cover": "cover.jpg", "title": f"Clip {index + 1}", "start": 0, "end": 10,
                             "made_at": START - index})
    job["created"] = START - 5000
    job["status"] = "done"
    jobs.save(job)

    check("daily auto-post is off until the owner turns it on", plan(START), 0)
    accounts.save_settings({"daily_auto": True, "daily_limit": 10, "daily_end": "17:00"})
    check("the first plan adds ten clips to each connected account", plan(START, rebalance=True), 20)
    view = posting.schedule(START - 86400, START + 86400)
    check("the Schedule page receives the daily settings", view["daily"],
          {"daily_auto": True, "daily_limit": 10, "daily_end": "17:00"})
    for account_id in ("acc_yt", "acc_ig"):
        rows = posts_for(account_id)
        check(f"{account_id} gets ten clips in their original order", [p["clip"] for p in rows], [f"clip{i:02d}" for i in range(1, 11)])
        check(f"{account_id} posts are spread between startup and 5 pm",
              len(rows) == 10 and rows[0]["due_at"] >= START and rows[-1]["due_at"] < at(0, 17)
              and all(left["due_at"] < right["due_at"] for left, right in zip(rows, rows[1:])))

    before = {p["id"]: p["due_at"] for p in posting._mine()}
    check("a routine check adds nothing and leaves every time alone", plan(START + 5), 0)
    check("routine checks do not keep moving the first post", {p["id"]: p["due_at"] for p in posting._mine()}, before)

    noon = at(0, 12)
    check("a restart does not duplicate the queue", plan(noon, rebalance=True), 0)
    check("a late startup re-spreads missed times without a catch-up burst",
          all(p["due_at"] >= noon and p["due_at"] < at(0, 17) for p in posting._mine() if p["status"] == "scheduled"))
    check("there are still only ten scheduled posts per account",
          [len(posts_for(account_id)) for account_id in ("acc_yt", "acc_ig")], [10, 10])

    evening = at(0, 18)
    with patch.object(posting.time, "time", return_value=evening):
        check("an automatic post due earlier cannot bulk catch up after 5 pm",
              all(not posting._auto_allowed(p) for p in posting._mine()))
    check("after 5 pm no more clips are added", plan(evening), 0)
    check("unfinished automatic posts wait for the next morning",
          all(p["auto_day"] == posting._day(at(1, 9)) and p["auto_hold"] and p["due_at"] == at(1, 9)
              for p in posting._mine() if p["status"] == "scheduled"))

    next_morning = at(1, 9)
    plan(next_morning, rebalance=True)
    check("the next startup spreads the waiting clips again",
          all(p["auto_day"] == posting._day(next_morning) and not p["auto_hold"] and p["due_at"] < at(1, 17)
              for p in posting._mine() if p["status"] == "scheduled"))

    for p in posts_for("acc_yt"):
        p.update(status="posted", posted_at=at(1, 10))
    following_morning = at(2, 9)
    check("the next day adds the next ten unposted clips", plan(following_morning, rebalance=True), 10)
    check("already posted clips are not chosen again",
          [p["clip"] for p in posts_for("acc_yt")], [f"clip{i:02d}" for i in range(11, 21)])

    next(p for p in posting._mine() if p["account"] == "acc_yt" and p["clip"] == "clip11")["status"] = "failed"
    next(p for p in posting._mine() if p["account"] == "acc_yt" and p["clip"] == "clip12")["status"] = "cancelled"
    third_morning = at(3, 9)
    plan(third_morning, rebalance=True)
    check("failed and cancelled attempts stay untouched",
          [p["clip"] for p in posts_for("acc_yt")], [f"clip{i:02d}" for i in range(13, 23)])

    manual_at = at(3, 15)
    with patch.object(posting.time, "time", return_value=third_morning):
        posting.enqueue(job, job["clips"][22], ["acc_yt"], at=manual_at)
    plan(third_morning + 60)
    todays_youtube = [p for p in posting._mine() if p["account"] == "acc_yt" and p["status"] in posting.OPEN + ("posted",)
                      and posting._day(posting._event_time(p)) == posting._day(third_morning)]
    check("a manual post takes one of today's ten slots", len(todays_youtube), 10)

    automatic = posts_for("acc_yt")[0]
    with patch.object(posting.time, "time", return_value=third_morning):
        posting.move(automatic["id"], manual_at)
    check("moving an automatic post by hand makes it manual", (automatic["auto_day"], automatic["auto_hold"]), ("", False))

    accounts._put({"id": "acc_tt", "platform": "tiktok", "name": "TikTok", "added": third_morning})
    check("a newly connected account gets its own ten unposted clips", plan(third_morning + 120), 10)
    check("the new account does not inherit another platform's posting history",
          [p["clip"] for p in posts_for("acc_tt")], [f"clip{i:02d}" for i in range(1, 11)])
    with patch.object(posting.time, "time", return_value=third_morning + 180):
        posting.on_clip_ready(job, job["clips"][24])
    check("a newly finished clip waits when every account has reached today's limit",
          not any(p["clip"] == "clip25" for p in posting._mine()))

    try:
        accounts.save_settings({"daily_end": "5 pm"})
        valid_time = False
    except ValueError:
        valid_time = True
    check("an unclear finishing time is refused", valid_time)
    accounts.save_settings({"daily_limit": 0})
    check("the daily limit cannot be set below one", accounts.settings()["daily_limit"], 1)

    newer = jobs.create({"type": "file", "path": "", "name": "new.mp4"}, {}, enqueue=False)
    newer["created"] = START + 10000
    newer["clips"] = [{"id": "new01", "status": "done", "made_at": START + 10001},
                      {"id": "new02", "status": "done", "made_at": START + 10002}]
    check("a newer video leads the backlog without reversing its own clips",
          [(item[0]["id"], item[1]["id"]) for item in posting._daily_clips()[:2]], [(newer["id"], "new01"), (newer["id"], "new02")])
    accounts.save_settings({"daily_limit": 10})
    plan(at(4, 9), rebalance=True)
    for account_id in ("acc_yt", "acc_ig", "acc_tt"):
        automatic = [p for p in posts_for(account_id) if p.get("auto_day")]
        check(f"a new video leads the next startup queue for {account_id}",
              [p["clip"] for p in automatic[:2]], ["new01", "new02"])

db.engine.dispose()
shutil.rmtree(os.environ["PEAKCUT_DATA"], ignore_errors=True)
print("ALL PASSED" if not fails else f"{len(fails)} FAILED")
sys.exit(1 if fails else 0)
