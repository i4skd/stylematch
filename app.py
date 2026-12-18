#!/usr/bin/env python3
"""
StyleMatch Editor (working name) — local prototype.

Give it:
  1) an inspiration video (file upload, a direct .mp4/.mov/.webm link,
     or a platform link if yt-dlp is installed), and
  2) your raw video.
It analyses the inspiration's edit rhythm (scene cuts / shot lengths,
aspect, brightness, saturation, loudness) and re-edits your raw video
with that rhythm: hard cuts on the same beat pattern, punch-in zooms,
optional silence removal, optional burned captions from your script lines,
loudness-normalised audio at AAC 48 kHz.

Honest limits: this copies measurable style (rhythm, framing, colour
energy, caption placement). It does not copy exact effects, transitions,
music or voices from the inspiration, and it does not auto-transcribe
speech in this version — paste caption lines if you want captions.

Run:  python3 app.py   then open http://127.0.0.1:8765
Needs: ffmpeg + ffprobe on PATH. Optional: yt-dlp for platform links.
"""
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from ui import INDEX_HTML  # noqa: E402

DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)
PORT = int(os.environ.get("PORT", "8765"))
MAX_BYTES = 600 * 1024 * 1024
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

FORMATS = {
    "9:16": (1080, 1920),
    "16:9": (1920, 1080),
    "1:1": (1080, 1080),
    "4:5": (1080, 1350),
}


def run(cmd, timeout=900):
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    return p


def ffprobe(path):
    p = run([
        "ffprobe", "-v", "error", "-show_entries",
        "format=duration:stream=codec_type,width,height,r_frame_rate,avg_frame_rate,sample_rate",
        "-of", "json", str(path),
    ])
    if p.returncode != 0:
        raise ValueError(f"Could not read video: {Path(path).name}")
    data = json.loads(p.stdout or "{}")
    streams = data.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if not video:
        raise ValueError(f"No video stream in {Path(path).name}")
    fps = 30.0
    for key in ("avg_frame_rate", "r_frame_rate"):
        val = video.get(key) or ""
        if "/" in val:
            num, den = val.split("/", 1)
            if float(den or 0) > 0:
                fps = float(num) / float(den)
                break
    return {
        "duration": float(data.get("format", {}).get("duration") or 0),
        "width": int(video.get("width") or 0),
        "height": int(video.get("height") or 0),
        "fps": round(fps, 2),
        "has_audio": audio is not None,
    }


def scene_cuts(path, duration):
    """Return cut timestamps (seconds) via ffmpeg scene detection."""
    p = run([
        "ffmpeg", "-hide_banner", "-i", str(path),
        "-filter:v", "select='gt(scene,0.32)',showinfo",
        "-f", "null", "-",
    ], timeout=600)
    cuts = []
    for m in re.finditer(r"pts_time:([0-9.]+)", p.stderr or ""):
        t = float(m.group(1))
        if 0.25 < t < duration - 0.25:
            if not cuts or t - cuts[-1] > 0.3:
                cuts.append(round(t, 3))
    return cuts


def silences(path):
    p = run([
        "ffmpeg", "-hide_banner", "-i", str(path),
        "-af", "silencedetect=noise=-35dB:d=0.35",
        "-f", "null", "-",
    ], timeout=600)
    starts = [float(x) for x in re.findall(r"silence_start:\s*([0-9.]+)", p.stderr or "")]
    ends = [float(x) for x in re.findall(r"silence_end:\s*([0-9.]+)", p.stderr or "")]
    out = []
    for i, s in enumerate(starts):
        e = ends[i] if i < len(ends) else s + 0.35
        out.append((s, e))
    return out


def colour_stats(path):
    """Average brightness (YAVG 0-255) and saturation (SATAVG) sampled at 2fps."""
    p = run([
        "ffmpeg", "-hide_banner", "-i", str(path),
        "-vf", "fps=2,signalstats,metadata=print",
        "-f", "null", "-",
    ], timeout=600)
    text = p.stderr or ""
    def avg(key):
        vals = [float(x) for x in re.findall(rf"lavfi\.signalstats\.{key}=([0-9.]+)", text)]
        return round(sum(vals) / len(vals), 1) if vals else None
    return {"brightness": avg("YAVG"), "saturation": avg("SATAVG")}


def loudness(path):
    p = run([
        "ffmpeg", "-hide_banner", "-i", str(path),
        "-af", "volumedetect", "-f", "null", "-",
    ], timeout=600)
    m = re.search(r"mean_volume:\s*(-?[0-9.]+) dB", p.stderr or "")
    return float(m.group(1)) if m else None


def analyse(path):
    info = ffprobe(path)
    cuts = scene_cuts(path, info["duration"])
    bounds = [0.0] + cuts + [info["duration"]]
    shots = [round(bounds[i + 1] - bounds[i], 3) for i in range(len(bounds) - 1)]
    shots = [s for s in shots if s > 0.15] or [info["duration"]]
    info.update({
        "cuts": cuts,
        "shot_lengths": shots,
        "avg_shot": round(sum(shots) / len(shots), 2),
        "cuts_per_minute": round(len(cuts) / max(info["duration"], 1) * 60, 1),
        "aspect": f"{info['width']}:{info['height']}",
        **colour_stats(path),
        "mean_volume_db": loudness(path) if info["has_audio"] else None,
    })
    return info


def download_inspiration(url, dest_dir):
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise ValueError("Inspiration link must start with http:// or https://")
    ext = Path(parsed.path).suffix.lower()
    if ext in (".mp4", ".mov", ".webm", ".m4v"):
        dest = dest_dir / f"inspiration{ext}"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 StyleMatch/0.1"})
        with urllib.request.urlopen(req, timeout=120) as r, open(dest, "wb") as f:
            total = 0
            while True:
                chunk = r.read(1024 * 256)
                if not chunk:
                    break
                total += len(chunk)
                if total > 300 * 1024 * 1024:
                    raise ValueError("Inspiration video is larger than 300 MB.")
                f.write(chunk)
        return dest
    # Platform link (YouTube / TikTok / Instagram ...): needs yt-dlp.
    ytdlp = shutil.which("yt-dlp")
    if not ytdlp:
        raise ValueError(
            "That is a platform link (YouTube/TikTok/Instagram). "
            "Install yt-dlp (pip install yt-dlp) so the app can fetch it, "
            "or download the inspiration video and upload the file instead."
        )
    out_tmpl = str(dest_dir / "inspiration.%(ext)s")
    p = run([ytdlp, "--no-playlist", "-f", "mp4/best[ext=mp4]/best",
             "--max-filesize", "300M", "-o", out_tmpl, url], timeout=600)
    files = sorted(dest_dir.glob("inspiration.*"))
    files = [f for f in files if f.suffix.lower() in (".mp4", ".mov", ".webm", ".m4v", ".mkv")]
    if p.returncode != 0 or not files:
        raise ValueError(
            "Could not fetch that link (the platform may block downloads). "
            "Download the inspiration video yourself and upload the file instead."
        )
    return files[0]


def keep_intervals(duration, silence_list, pad=0.08):
    intervals = []
    cursor = 0.0
    for s, e in silence_list:
        s = max(cursor, s + pad)
        if s - cursor > 0.25:
            intervals.append((cursor, s))
        cursor = max(cursor, e - pad)
    if duration - cursor > 0.25:
        intervals.append((cursor, duration))
    return intervals or [(0.0, duration)]


def render_cleaned(raw, info, intervals, job_dir):
    """Concatenate the non-silent parts of the raw video into one file."""
    if len(intervals) == 1 and intervals[0][0] == 0 and abs(intervals[0][1] - info["duration"]) < 0.05:
        return raw, info["duration"]
    parts = []
    for i, (s, e) in enumerate(intervals):
        part = job_dir / f"keep-{i:03d}.mp4"
        cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
               "-ss", f"{s:.3f}", "-i", str(raw), "-t", f"{e - s:.3f}"]
        if info["has_audio"]:
            cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                    "-c:a", "aac", "-ar", "48000", "-ac", "2"]
        else:
            cmd += ["-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
                    "-shortest", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                    "-c:a", "aac", "-ar", "48000", "-ac", "2"]
        cmd.append(str(part))
        p = run(cmd)
        if p.returncode != 0:
            raise ValueError("Failed while removing silences from the raw video.")
        parts.append(part)
    list_file = job_dir / "keep-list.txt"
    list_file.write_text("".join(f"file '{p}'\n" for p in parts))
    cleaned = job_dir / "cleaned.mp4"
    p = run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
             "-f", "concat", "-safe", "0", "-i", str(list_file),
             "-c", "copy", str(cleaned)])
    if p.returncode != 0:
        raise ValueError("Failed while joining the cleaned raw video.")
    return cleaned, ffprobe(cleaned)["duration"]


def caption_lines(text):
    lines = [ln.strip() for ln in re.split(r"[\n\r]+", text or "") if ln.strip()]
    if len(lines) == 1 and len(lines[0]) > 60:
        lines = [s.strip() for s in re.split(r"(?<=[.!?؟])\s+", lines[0]) if s.strip()]
    return lines


def edit_video(raw_path, insp_path, opts, job_dir):
    insp = analyse(insp_path)
    raw_info = ffprobe(raw_path)

    # 1) Optional silence removal on the raw video.
    removed_silence = 0.0
    source, source_duration = raw_path, raw_info["duration"]
    if opts["remove_silence"] and raw_info["has_audio"]:
        sil = silences(raw_path)
        intervals = keep_intervals(raw_info["duration"], sil)
        source, source_duration = render_cleaned(raw_path, raw_info, intervals, job_dir)
        removed_silence = round(raw_info["duration"] - source_duration, 2)
    src_info = ffprobe(source)

    # 2) Shot plan from the inspiration rhythm.
    shots = list(insp["shot_lengths"])
    if opts["intensity"] == "calm":
        shots = [s * 1.6 for s in shots]
    elif opts["intensity"] == "fast":
        shots = [max(0.5, s * 0.65) for s in shots]
    target = min(source_duration, insp["duration"]) if opts["match_duration"] else source_duration
    plan = []
    t = 0.0
    i = 0
    while t < target - 0.2:
        length = shots[i % len(shots)]
        length = min(length, target - t)
        if length < 0.35 and plan:
            plan[-1] += length
            break
        plan.append(round(length, 3))
        t += length
        i += 1
    if not plan:
        plan = [round(target, 3)]

    # 3) Colour energy matched loosely to the inspiration.
    sat = 1.0
    if insp.get("saturation"):
        sat = max(0.85, min(1.35, insp["saturation"] / 55.0))
    bright = 0.0
    if insp.get("brightness"):
        bright = max(-0.06, min(0.06, (insp["brightness"] - 110) / 900.0))

    width, height = FORMATS.get(opts["format"], FORMATS["9:16"])
    lines = caption_lines(opts["captions"])
    zooms = [1.0, 1.14, 1.0, 1.24, 1.08, 1.18]
    if opts["intensity"] == "calm":
        zooms = [1.0, 1.06, 1.0, 1.1]

    segments = []
    cursor = 0.0
    for idx, length in enumerate(plan):
        zoom = zooms[idx % len(zooms)]
        sw = int(math.ceil(width * zoom / 2) * 2)
        sh = int(math.ceil(height * zoom / 2) * 2)
        vf = (f"scale={sw}:{sh}:force_original_aspect_ratio=increase,"
              f"crop={width}:{height},setsar=1,fps=30,"
              f"eq=saturation={sat:.2f}:brightness={bright:.3f}:contrast=1.04")
        if lines:
            cap_file = job_dir / f"cap-{idx:03d}.txt"
            cap_file.write_text(lines[idx % len(lines)], encoding="utf-8")
            style = opts.get("caption_style", "bottom")
            if style == "center":  # big kinetic hook text, centre screen
                fontsize = max(44, int(width * 0.075))
                vf += (f",drawtext=fontfile={FONT}:textfile={cap_file}:"
                       f"fontsize={fontsize}:fontcolor=white:borderw=4:bordercolor=black@0.85:"
                       f"x=(w-text_w)/2:y=(h-text_h)/2:line_spacing=10")
            elif style == "minimal":  # small cinematic subtitle, no box
                fontsize = max(28, int(width * 0.036))
                vf += (f",drawtext=fontfile={FONT}:textfile={cap_file}:"
                       f"fontsize={fontsize}:fontcolor=white:borderw=2:bordercolor=black@0.8:"
                       f"x=(w-text_w)/2:y=h-text_h-{int(height * 0.07)}:line_spacing=6")
            else:  # bottom box, UGC style
                fontsize = max(34, int(width * 0.052))
                vf += (f",drawtext=fontfile={FONT}:textfile={cap_file}:"
                       f"fontsize={fontsize}:fontcolor=white:borderw=3:bordercolor=black@0.75:"
                       f"box=1:boxcolor=black@0.45:boxborderw=16:"
                       f"x=(w-text_w)/2:y=h-text_h-{int(height * 0.13)}:line_spacing=8")
        seg = job_dir / f"seg-{idx:03d}.mp4"
        cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
               "-ss", f"{cursor:.3f}", "-i", str(source), "-t", f"{length:.3f}"]
        if src_info["has_audio"]:
            cmd += ["-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-ac", "2",
                    "-b:a", "160k"]
        else:
            cmd += ["-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
                    "-vf", vf, "-map", "0:v", "-map", "1:a", "-shortest",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-ac", "2"]
        cmd.append(str(seg))
        p = run(cmd)
        if p.returncode != 0:
            raise ValueError(f"Rendering failed on segment {idx + 1}. {p.stderr[-300:]}")
        segments.append(seg)
        cursor += length

    # 4) Join + loudness normalise (AAC 48 kHz).
    list_file = job_dir / "seg-list.txt"
    list_file.write_text("".join(f"file '{s}'\n" for s in segments))
    joined = job_dir / "joined.mp4"
    p = run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
             "-f", "concat", "-safe", "0", "-i", str(list_file), "-c", "copy", str(joined)])
    if p.returncode != 0:
        raise ValueError("Failed while joining the edited segments.")
    output = job_dir / "edited.mp4"
    p = run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
             "-i", str(joined), "-c:v", "copy",
             "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
             "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "160k",
             "-movflags", "+faststart", str(output)])
    if p.returncode != 0:
        shutil.copyfile(joined, output)

    out_info = ffprobe(output)
    report = {
        "inspiration": {k: insp[k] for k in
                        ("duration", "width", "height", "fps", "cuts", "shot_lengths",
                         "avg_shot", "cuts_per_minute", "brightness", "saturation",
                         "mean_volume_db")},
        "raw": {"duration": raw_info["duration"], "width": raw_info["width"],
                "height": raw_info["height"], "has_audio": raw_info["has_audio"]},
        "edit": {
            "segments": len(plan),
            "segment_lengths": plan,
            "output_duration": round(out_info["duration"], 2),
            "output_size": f"{out_info['width']}x{out_info['height']}",
            "removed_silence_seconds": removed_silence,
            "captions_burned": bool(lines),
            "saturation_applied": round(sat, 2),
        },
    }
    return output, report


# ---------- tiny multipart parser (stdlib only) ----------

def parse_multipart(body, content_type):
    m = re.search(r"boundary=([^;]+)", content_type or "")
    if not m:
        raise ValueError("Bad upload (no boundary).")
    boundary = m.group(1).strip().strip('"').encode()
    fields, files = {}, {}
    for part in body.split(b"--" + boundary):
        if part in (b"", b"--", b"--\r\n", b"\r\n"):
            continue
        if part.startswith(b"\r\n"):
            part = part[2:]
        if part.endswith(b"--"):
            part = part[:-2]
        if part.endswith(b"\r\n"):
            part = part[:-2]
        head, sep, data = part.partition(b"\r\n\r\n")
        if not sep:
            continue
        head_text = head.decode("utf-8", "ignore")
        name_m = re.search(r'name="([^"]+)"', head_text)
        if not name_m:
            continue
        name = name_m.group(1)
        file_m = re.search(r'filename="([^"]*)"', head_text)
        if file_m and file_m.group(1):
            files[name] = (Path(file_m.group(1)).name, data)
        else:
            fields[name] = data.decode("utf-8", "ignore")
    return fields, files


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

    def send_json(self, obj, status=200):
        body = json.dumps(obj).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = unquote(urlparse(self.path).path)
        if path in ("/", "/index.html"):
            body = INDEX_HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-store, must-revalidate")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if path.startswith("/examples/"):
            rel = Path(path[len("/examples/"):]).name
            f = (ROOT / "examples-styled" / rel).resolve()
            if f.is_file() and f.suffix.lower() == ".mp4":
                body = f.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "video/mp4")
                self.send_header("Cache-Control", "public, max-age=86400")
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Accept-Ranges", "bytes")
                self.end_headers()
                self.wfile.write(body)
                return
        if path.startswith("/outputs/"):
            rel = path[len("/outputs/"):]
            f = (DATA / rel).resolve()
            if DATA.resolve() in f.parents and f.is_file():
                body = f.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "video/mp4")
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Accept-Ranges", "bytes")
                self.end_headers()
                self.wfile.write(body)
                return
        self.send_json({"error": "Not found"}, 404)

    def do_POST(self):
        if urlparse(self.path).path != "/api/edit":
            self.send_json({"error": "Not found"}, 404)
            return
        length = int(self.headers.get("Content-Length") or 0)
        if length <= 0 or length > MAX_BYTES:
            self.send_json({"error": "Upload too large (max 600 MB total)."}, 413)
            return
        try:
            body = self.rfile.read(length)
            fields, files = parse_multipart(body, self.headers.get("Content-Type", ""))
            if "raw" not in files:
                raise ValueError("Upload your raw video first.")
            job_id = time.strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:6]
            job_dir = DATA / job_id
            job_dir.mkdir(parents=True)

            raw_name, raw_data = files["raw"]
            raw_path = job_dir / ("raw" + (Path(raw_name).suffix.lower() or ".mp4"))
            raw_path.write_bytes(raw_data)

            if "inspiration" in files:
                insp_name, insp_data = files["inspiration"]
                insp_path = job_dir / ("inspiration" + (Path(insp_name).suffix.lower() or ".mp4"))
                insp_path.write_bytes(insp_data)
            elif (fields.get("inspiration_url") or "").strip():
                insp_path = download_inspiration(fields["inspiration_url"].strip(), job_dir)
            else:
                raise ValueError("Paste an inspiration link or upload the inspiration video.")

            opts = {
                "format": fields.get("format", "9:16"),
                "intensity": fields.get("intensity", "match"),
                "remove_silence": fields.get("remove_silence") == "on",
                "match_duration": fields.get("match_duration") == "on",
                "captions": fields.get("captions", ""),
                "caption_style": fields.get("caption_style", "bottom"),
            }
            output, report = edit_video(raw_path, insp_path, opts, job_dir)
            self.send_json({
                "ok": True,
                "output_url": f"/outputs/{job_id}/edited.mp4",
                "report": report,
            })
        except Exception as exc:  # keep the message human
            self.send_json({"error": str(exc)}, 400)


if __name__ == "__main__":
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        print("ffmpeg/ffprobe not found on PATH. Install ffmpeg first.")
        sys.exit(1)
    print(f"StyleMatch Editor running at http://127.0.0.1:{PORT}")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
