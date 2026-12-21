"""Extract only requested reference frames, caching timestamps and PNGs."""
import argparse
from bisect import bisect_right
import json
from pathlib import Path
import subprocess

p = argparse.ArgumentParser()
p.add_argument("movie", type=Path)
p.add_argument("cache", type=Path)
pick = p.add_mutually_exclusive_group(required=True)
pick.add_argument("--frames", type=int, nargs="+")
pick.add_argument("--angles", type=float, nargs="+")
p.add_argument("--marks", help="Increasing degrees:frame pairs, ending at 360:exclusive_end")
p.add_argument("--reverse", action="store_true")
a = p.parse_args()
src = a.movie.resolve(strict=True)
st = src.stat()
stamp = [str(src), st.st_size, st.st_mtime_ns]
a.cache.mkdir(exist_ok=True, parents=True)
index = a.cache / "source.json"
if index.exists():
    meta = json.loads(index.read_text(encoding="utf-8"))
    if meta["source"] != stamp:
        p.error("Source changed. Use a new cache directory.")
else:
    raw = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_frames", "-show_entries", "frame=best_effort_timestamp_time", "-of", "json", str(src)])
    pts = [float(f["best_effort_timestamp_time"]) for f in json.loads(raw)["frames"]]
    if not pts or any(x >= y for x, y in zip(pts, pts[1:])):
        p.error("Expected strictly increasing video timestamps")
    meta = {"source": stamp, "seconds": [round(t-pts[0], 6) for t in pts]}
    index.write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
times = meta["seconds"]
count = len(times)
if a.marks:
    pairs = [s.split(":") for s in a.marks.split(",")]
    degrees, frames = zip(*[(float(d), int(f)) for d, f in pairs])
else:
    degrees, frames = (0, 360), (0, count)
if (degrees[0] != 0 or degrees[-1] != 360 or frames[0] < 0 or frames[-1] > count
        or any(x >= y for seq in (degrees, frames) for x, y in zip(seq, seq[1:]))):
    p.error("Marks must increase from 0 to 360 within the clip")


def interpolate(x, xs, ys):
    i = bisect_right(xs, x) - 1
    return ys[i] + (ys[i+1]-ys[i]) * (x-xs[i]) / (xs[i+1]-xs[i])


sign = -1 if a.reverse else 1
for request in a.angles or a.frames:
    if a.angles:
        f = interpolate((request*sign) % 360, degrees, frames)
        n = int(f + .5)
        if n == frames[-1]:
            n = frames[0]
    else:
        n = request
    if not 0 <= n < count:
        p.error(f"Frame outside source: {n}")
    angle = (sign * interpolate(n, frames, degrees)) % 360 if frames[0] <= n < frames[-1] else None
    out = a.cache / f"f{n:06}.png"
    if not out.exists():
        # Seek inside the preceding timestamp interval to avoid rounding into n+1.
        seek = (times[n-1]+times[n])/2 if n else 0
        tmp = out.with_suffix(".part.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{seek:.9f}", "-i", str(src),
            "-map", "0:v:0", "-frames:v", "1", "-fps_mode", "passthrough", str(tmp)], check=True)
        tmp.replace(out)
    print(json.dumps({"request": request, "frame": n, "seconds": times[n],
        "estimated_angle": None if angle is None else round(angle, 6), "file": str(out)}))
