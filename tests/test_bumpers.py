"""Private intros and outros are joined once, in order, into the finished clip."""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

os.environ["PEAKCUT_DATA"] = tempfile.mkdtemp(prefix="pc-bumpers-")
os.environ.update(DATABASE_URL="", PEAKCUT_ACCOUNTS="0", PEAKCUT_PUBLIC_URL="http://127.0.0.1:8765")
sys.path.insert(0, ".")
from fastapi.testclient import TestClient  # noqa: E402
from PIL import Image  # noqa: E402
from studio import bumpers, ctx, db, media, render, server, templates  # noqa: E402

fails = []
root = Path(os.environ["PEAKCUT_DATA"])


def check(name, got, want=True):
    ok = want(got) if callable(want) else got == want
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"   got {got!r}"))
    ok or fails.append(name)


def video(path, color, seconds, width=180, height=320, fps=30, audio=True):
    inputs = ["-f", "lavfi", "-i", f"color=c={color}:s={width}x{height}:r={fps}:d={seconds}"]
    if audio:
        inputs += ["-f", "lavfi", "-i", f"sine=frequency=440:d={seconds}"]
    subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-c:v", "libx264", "-preset", "ultrafast",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(path)], check=True)


def centre(path, at=None):
    if at is None:
        return Image.open(path).convert("RGB").getpixel((90, 160))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(at), "-i", str(path), "-frames:v", "1",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    middle = (160 * 180 + 90) * 3
    return tuple(raw[middle:middle + 3])


def reddish(pixel):
    return pixel[0] > 180 and pixel[1] < 80 and pixel[2] < 80


def greenish(pixel):
    return pixel[1] > 100 and pixel[0] < 80 and pixel[2] < 80


def blueish(pixel):
    return pixel[2] > 180 and pixel[0] < 80 and pixel[1] < 80


with ctx.as_user("test_user"):
    intro = root / "intro.mp4"
    video(intro, "red", 1, width=90, height=90, fps=12, audio=False)
    info = media.probe(intro, require_audio=False)
    check("a silent intro is accepted", info["audio"], False)
    bumpers.attach("intro", intro, "Opening.mp4")
    check("an upload is enabled automatically", bumpers.public()["intro"]["enabled"], True)
    check("the browser never receives a server path", "path" in bumpers.public()["intro"], False)
    bumpers.set_enabled("intro", False)
    with bumpers.rendering() as selected:
        check("off means no intro is rendered", selected, [])
    bumpers.set_enabled("intro", True)
    with bumpers.rendering() as selected:
        check("on selects the intro", [item["slot"] for item in selected], ["intro"])
        old_path = selected[0]["path"]
        replacement = root / "replacement.mp4"
        video(replacement, "red", 1, audio=False)
        bumpers.attach("intro", replacement, "New opening.mp4")
        check("replacement cannot remove a video being rendered", old_path.is_file(), True)
    check("an unused old version is cleaned after rendering", old_path.exists(), False)

with ctx.as_user("another_user"):
    check("another user cannot see the first user's intro", bumpers.public()["intro"]["has_video"], False)

with ctx.as_user("test_user"):
    main = root / "main.mp4"
    outro = root / "outro.mp4"
    video(main, "green", 2)
    video(outro, "blue", 1, width=240, height=134, fps=24)
    bumpers.attach("outro", outro, "Ending.mp4")
    with bumpers.rendering() as selected:
        check("both sections are selected in rendering order", [item["slot"] for item in selected], ["intro", "outro"])
        render.W, render.H = 180, 320
        render._qsv_ok = False
        clip = {"start": 0, "end": 2, "look": templates.legacy("clean", "crop"), "captions": False,
                "hook": "", "title": "Test", "description": ""}
        out = render.render_clip(main, root / "out", "joined", clip, [], 180, 320, extras={"bumpers": selected})
        joined = root / "out" / out["file"]
        check("the finished duration is intro plus main plus outro", abs(media.probe(joined, False)["duration"] - 4) < 0.2, True)
        check("intro comes first", reddish(centre(joined, 0.5)), True)
        check("the original clip is in the middle", greenish(centre(joined, 2)), True)
        check("outro comes last", blueish(centre(joined, 3.5)), True)
        check("the cover comes from the main clip, not the intro", greenish(centre(root / "out" / out["cover"])), True)
        check("the finished file has audio", media.probe(joined, False)["audio"], True)
        only_outro = [item for item in selected if item["slot"] == "outro"]
        again = render.render_clip(main, root / "out", "again", clip, [], 180, 320, extras={"bumpers": only_outro})
        check("making it again from the source never duplicates the intro", abs(media.probe(root / "out" / again["file"], False)["duration"] - 3) < 0.2, True)

db.init()
client = TestClient(server.app, base_url="http://127.0.0.1:8765", follow_redirects=False)
origin = {"Origin": "http://127.0.0.1:8765"}
route_video = root / "route.mp4"
video(route_video, "yellow", 0.5, audio=False)
check("both sections start empty", client.get("/api/bumpers").json()["intro"]["has_video"], False)
check("a video uploads through the private settings route",
      client.post("/api/bumpers/intro", files={"file": ("intro.mp4", route_video.read_bytes(), "video/mp4")}, headers=origin).status_code, 200)
check("the saved video has a private preview", client.get("/api/bumpers/intro/media").status_code, 200)
check("the switch works independently", client.patch("/api/bumpers/intro", json={"enabled": False}, headers=origin).json()["intro"]["enabled"], False)
check("a non-video extension is refused", client.post("/api/bumpers/intro", files={"file": ("bad.exe", b"MZ", "application/octet-stream")}, headers=origin).status_code, 400)
check("another website cannot upload a bumper",
      client.post("/api/bumpers/intro", files={"file": ("intro.mp4", route_video.read_bytes(), "video/mp4")}, headers={"Origin": "https://evil.example"}).status_code, 403)
check("remove clears the saved video", client.delete("/api/bumpers/intro", headers=origin).json()["intro"]["has_video"], False)
db.engine.dispose()

shutil.rmtree(root, ignore_errors=True)
print("ALL PASSED" if not fails else f"{len(fails)} FAILED")
sys.exit(1 if fails else 0)
