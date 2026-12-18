<div align="center">

<img src="icon.png" width="96" alt="StyleMatch logo" />

# StyleMatch

**Edit like the reference.**

Paste a link to a video whose editing style you love, drop your raw footage,
and StyleMatch re-edits your video with the same rhythm — cuts, pacing,
punch-in zooms, captions and loudness.

[![Python](https://img.shields.io/badge/Python-3.9%2B-2F6BFF?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![ffmpeg](https://img.shields.io/badge/ffmpeg-required-0A0E1A?style=flat-square&logo=ffmpeg&logoColor=white)](https://ffmpeg.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-2F6BFF?style=flat-square)](LICENSE)
[![Runs locally](https://img.shields.io/badge/Runs-100%25%20locally-0A0E1A?style=flat-square)](#run-it-on-localhost)

</div>

---

## What it does

StyleMatch analyses a **reference video** and measures its editing style:

- **Cut rhythm** — where the cuts are and how long each shot lasts
- **Pacing** — cuts per minute and average shot length
- **Colour energy** — average brightness and saturation
- **Loudness** — mean volume of the reference audio

Then it re-edits **your raw video** with that style:

- Hard cuts on the reference shot-length plan
- Alternating punch-in zooms
- Silence removal from your footage (optional)
- Burned captions in 3 styles — **UGC box**, big centre **Hook**, minimal **Cinema**
- Loudness normalisation, output as MP4 (H.264 + AAC 48 kHz)

Six built-in style presets ship with real example videos, each edited in its
own style: **UGC Hook**, **Kinetic Stomp**, **Cinema Cut**, **SaaS Explainer**,
**Story Beat** and **Exact Match**.

> **Honest limits:** StyleMatch copies the *measurable* style — rhythm, shot
> lengths, zooms, colour energy, caption placement, loudness. It does not copy
> exact effects, transitions, animations, stickers, music or voice, and it
> does not transcribe speech yet (captions come from lines you paste).

## Run it on localhost

### 1. Requirements

- **Python 3.9+** — [python.org](https://www.python.org/downloads/)
- **ffmpeg + ffprobe** on your PATH — [ffmpeg.org](https://ffmpeg.org/download.html)
- Optional: **yt-dlp** for YouTube / TikTok / Instagram reference links
  (`pip install yt-dlp`). Direct `.mp4` links and file uploads work without it.

No Python packages to install — the app uses only the standard library.

### 2. Clone and start

```bash
git clone https://github.com/i4skd/stylematch.git
cd stylematch
python3 app.py
```

On Windows, use the Python launcher instead:

```powershell
git clone https://github.com/i4skd/stylematch.git
cd stylematch
py app.py
```

### 3. Open it

Open your browser at:

```
http://127.0.0.1:8765
```

Keep the terminal open while you use it — that terminal *is* the server.
Press `Ctrl+C` in the terminal to stop it.

To use a different port:

```bash
PORT=9000 python3 app.py
```

### 4. Make your first edit

1. **Step 1 — Reference:** paste a video link (direct `.mp4` link, or a
   YouTube/TikTok/Instagram link if yt-dlp is installed) or upload the
   reference video file.
2. **Step 2 — Your footage:** drop your raw video.
3. Pick a style preset, format (**9:16**, 4:5, 1:1 or 16:9), cut intensity
   and caption style. Paste caption lines if you want burned captions —
   one caption per line.
4. Click **Generate**, wait for the render, preview the result and download
   the MP4.

Everything runs on your machine. Your videos are never uploaded anywhere;
renders are saved locally in the `data/` folder.

## How it works

```
reference video ──► analyse ──► shot plan ──┐
                                            ├──► ffmpeg render ──► edited.mp4
your raw video ──► silence removal ─────────┘
```

| Piece | Technology |
| --- | --- |
| Server | Python standard library (`http.server`), no framework |
| Analysis & rendering | ffmpeg / ffprobe (scene-cut detection, silence detection, colour stats, loudnorm) |
| Interface | Hand-written HTML/CSS/JS — Space Grotesk, Inter, JetBrains Mono, animated 3D |
| Platform links | yt-dlp (optional) |

## Project structure

```
stylematch/
├── app.py              # server + analysis + editing engine
├── ui.py               # the whole web interface
├── examples-styled/    # 6 example videos, each edited in its style
├── icon.png            # app icon
├── requirements.txt    # no dependencies — standard library only
└── README.md
```

## Troubleshooting

| Problem | Fix |
| --- | --- |
| `ffmpeg/ffprobe not found on PATH` | Install ffmpeg and reopen the terminal |
| `can't open file app.py` | You are not inside the folder — run `cd stylematch` first |
| Page does not open | Check the terminal is still running and open `http://127.0.0.1:8765` |
| Platform link fails | Install yt-dlp (`pip install yt-dlp`) or download the reference and upload the file |
| Old design still shows | Hard-refresh the page (`Ctrl+Shift+R`) and check the footer version |

## Roadmap

- [ ] Auto-captions with Whisper (Darija / Arabic / French)
- [ ] Word-by-word animated captions
- [ ] More style presets
- [ ] Hosted version

## License

[MIT](LICENSE) — free to use, modify and share.

---

<div align="center">

Built by **Issam Keddar** · Algeria

*Paste a link. Drop your footage. Generate.*

</div>
