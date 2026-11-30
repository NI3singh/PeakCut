"""The clip allowance grows with the video instead of stopping at six for every length."""
import sys
sys.path.insert(0, ".")
from studio import jobs  # noqa: E402

fails = []


def check(name, got, want):
    ok = got == want
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"   got {got!r}, wanted {want!r}"))
    ok or fails.append(name)


check("six per hour: half an hour through three hours",
      [jobs.clip_limit({"max_clips": 6}, minutes * 60) for minutes in (30, 60, 120, 180)], [6, 6, 12, 18])
check("a custom rate scales the same way",
      [jobs.clip_limit({"max_clips": 2}, minutes * 60) for minutes in (30, 60, 120)], [2, 2, 4])
check("the default is used when no setting is given", jobs.clip_limit({}, 7200), 12)
check("a broken duration cannot reduce the allowance", jobs.clip_limit({"max_clips": 6}, 0), 6)

print("ALL PASSED" if not fails else f"{len(fails)} FAILED")
sys.exit(1 if fails else 0)
