"""Template: Low-RAM 65s 9:16 video assembler (voice + flash-forward hook + archival labels).

WHY LOW-RAM:
- Uses two separate fast-seeked inputs (-ss/-t) instead of `split=2` + late `trim` + `concat`
  (which buffers ~1,700 uncompressed 1080p frames = ~7 GB RAM and can freeze Windows!).
- Loops each label PNG ONLY for its own active duration, shifts PTS with setpts, adds -threads 4.
- Result: ~1 GB peak RAM, ~15-35s per 65s 1080x1920 video.

USAGE:
  1. Edit EP_CONFIG below for your episode.
  2. Run with the kit's .venv python:
       .venv\\Scripts\\python.exe build_short_vo_lowram.py
"""
from pathlib import Path
import json, subprocess
import numpy as np
import soundfile as sf

SR = 48000
DUR = 65.0
N = int(SR * DUR)


def decode_trim(path, trim_end=None):
    tmp = path.parent / f"_tmp_{path.stem}.wav"
    af = f"atrim=0:{trim_end:.3f}" if trim_end is not None else "anull"
    subprocess.run([
        "ffmpeg", "-y", "-i", str(path), "-af", af,
        "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(tmp),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    y, _ = sf.read(tmp, dtype="float64", always_2d=True)
    tmp.unlink(missing_ok=True)
    return y


def tighten_pauses(y, trims):
    """Shorten dead-air pauses: trims = [(start_s, end_s, keep_s), ...]."""
    if not trims:
        return y
    pieces, cur, xf = [], 0, int(0.015 * SR)
    for t0, t1, keep_s in sorted(trims):
        s0, s1, kn = int(t0 * SR), int(t1 * SR), int(keep_s * SR)
        half = kn // 2
        pieces.append(y[cur:s0 + half])
        cur = max(s0 + half, s1 - (kn - half))
    pieces.append(y[cur:])
    out = pieces[0].copy()
    for nxt in pieces[1:]:
        n_xf = min(xf, len(out), len(nxt))
        if n_xf > 0:
            fade = np.linspace(0, 1, n_xf)[:, None]
            out[-n_xf:] = out[-n_xf:] * (1 - fade) + nxt[:n_xf] * fade
            out = np.vstack([out, nxt[n_xf:]])
        else:
            out = np.vstack([out, nxt])
    return out


def apply_tempo(y, tempo, parent):
    if abs(tempo - 1.0) <= 1e-3:
        return y
    t_in, t_out = parent / "_tmp_tin.wav", parent / "_tmp_tout.wav"
    sf.write(t_in, y, SR, subtype="PCM_16")
    subprocess.run([
        "ffmpeg", "-y", "-i", str(t_in), "-af", f"atempo={tempo:.4f}",
        "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(t_out),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    out, _ = sf.read(t_out, dtype="float64", always_2d=True)
    t_in.unlink(missing_ok=True)
    t_out.unlink(missing_ok=True)
    return out


def rms_norm(y, target=0.14):
    mono = np.mean(y, axis=1)
    win = int(0.05 * SR)
    fr = np.sqrt(np.convolve(mono ** 2, np.ones(win) / win, mode="valid"))
    act = fr[fr > 0.01]
    cur = float(np.median(act)) if len(act) else 0.05
    return y * (target / max(cur, 1e-6))


def place(buf, clip, t_s, g=1.0):
    i0 = int(round(t_s * SR))
    s0, d0 = max(0, -i0), max(0, i0)
    cnt = min(len(clip) - s0, len(buf) - d0)
    if cnt > 0:
        buf[d0:d0 + cnt] += clip[s0:s0 + cnt] * g


def build_episode(ep_dir, raw_name, bed_name, out_name, hook_slice, clip_specs, scene_timings=None):
    ep_dir = Path(ep_dir)
    audio_dir = ep_dir / "audio"
    labels_dir = ep_dir / "labels"
    out_dir = ep_dir / "out"
    work_dir = out_dir / "_work"
    work_dir.mkdir(parents=True, exist_ok=True)

    raw = work_dir / raw_name if (work_dir / raw_name).exists() else out_dir / raw_name
    hook_png = labels_dir / "hook0.png"
    out_mp4 = out_dir / out_name

    # Mix voiceover + ducked earshot ambience/SFX bed
    vo = np.zeros((N, 2), dtype=np.float64)
    print(f"=== {ep_dir.name} VO TIMELINE ===")
    for fn, start_s, trim_end, trims, tempo in clip_specs:
        y = decode_trim(audio_dir / fn, trim_end=trim_end)
        y = tighten_pauses(y, trims)
        y = apply_tempo(y, tempo, audio_dir)
        y = rms_norm(y)
        place(vo, y, start_s)
        print(f"  {fn}: {start_s:.2f}s -> {start_s + len(y)/SR:.2f}s (dur {len(y)/SR:.2f}s, tempo {tempo:.3f}x)")

    bed, _ = sf.read(audio_dir / bed_name, dtype="float64", always_2d=True)
    bed = bed[:N] if len(bed) >= N else np.pad(bed, ((0, N - len(bed)), (0, 0)))
    env = np.sqrt(np.convolve(np.mean(vo ** 2, axis=1), np.ones(int(0.18 * SR)) / int(0.18 * SR), mode="same"))
    duck = 1.0 - 0.56 * np.clip((env - 0.015) / 0.04, 0.0, 1.0)
    mix = vo + bed * (0.95 * duck)[:, None]
    pk = float(np.max(np.abs(mix)))
    if pk > 0.90:
        mix *= 0.90 / pk
    final_wav = audio_dir / f"{ep_dir.name}_final_vo.wav"
    sf.write(final_wav, mix, SR, subtype="PCM_16")

    if scene_timings is None:
        scene_timings = [
            ("scene1.png",  1.80, 10.55, 0.30),
            ("scene2.png", 10.75, 21.15, 0.32),
            ("scene3.png", 21.75, 32.15, 0.32),
            ("scene4.png", 32.75, 43.15, 0.32),
            ("scene5.png", 43.75, 54.15, 0.32),
            ("scene6.png", 54.75, 64.65, 0.32),
        ]

    hx0, hx1 = hook_slice
    h_dur = hx1 - hx0
    inputs = [
        "-ss", f"{hx0:.2f}", "-t", f"{h_dur:.2f}", "-i", str(raw),
        "-ss", f"{h_dur:.2f}", "-t", f"{DUR - h_dur:.2f}", "-i", str(raw),
        "-loop", "1", "-framerate", "30", "-t", f"{h_dur:.2f}", "-i", str(hook_png),
    ]
    for fn, t0, t1, _ in scene_timings:
        inputs += ["-loop", "1", "-framerate", "30", "-t", f"{t1 - t0:.2f}", "-i", str(labels_dir / fn)]
    inputs += ["-i", str(final_wav)]

    fc = [
        "[0:v]setpts=PTS-STARTPTS[vhook]",
        "[1:v]setpts=PTS-STARTPTS[vmain]",
        "[vhook][vmain]concat=n=2:v=1:a=0[vbase]",
        f"[2:v]format=rgba,fade=t=out:st={h_dur - 0.22:.2f}:d=0.22:alpha=1,setpts=PTS-STARTPTS[hk]",
        f"[vbase][hk]overlay=0:0:enable='between(t,0,{h_dur:.2f})':eof_action=pass:format=auto[v0]",
    ]
    prev = "[v0]"
    for i, (fn, t0, t1, fd) in enumerate(scene_timings, start=3):
        dur_l = t1 - t0
        fc.append(
            f"[{i}:v]format=rgba,"
            f"fade=t=in:st=0:d={fd:.2f}:alpha=1,"
            f"fade=t=out:st={dur_l - fd:.2f}:d={fd:.2f}:alpha=1,"
            f"setpts=PTS-STARTPTS+{t0:.2f}/TB[l{i}]"
        )
        nxt = f"[v{i}]" if i < len(scene_timings) + 2 else "[vout]"
        fc.append(f"{prev}[l{i}]overlay=0:0:enable='between(t,{t0:.2f},{t1:.2f})':eof_action=pass:format=auto{nxt}")
        prev = nxt

    aidx = len(scene_timings) + 3
    fc.append(f"[{aidx}:a]loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,atrim=0:{DUR:.2f},afade=t=out:st={DUR-0.7:.2f}:d=0.7[aout]")

    subprocess.run([
        "ffmpeg", "-y", "-threads", "4", *inputs, "-filter_complex", ";".join(fc),
        "-map", "[vout]", "-map", "[aout]", "-t", f"{DUR:.2f}",
        "-c:v", "libx264", "-profile:v", "high", "-preset", "veryfast", "-crf", "18",
        "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
        "-g", "30", "-bf", "2", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", str(out_mp4),
    ], check=True)
    info = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-print_format", "json", "-show_format", str(out_mp4)
    ], text=True))
    print(f"FINAL -> {out_mp4} ({int(info['format']['size'])/1048576:.2f} MB, {float(info['format']['duration']):.3f}s)")


if __name__ == "__main__":
    print("Edit __main__ with your episode path, raw MP4 name, earshot mix WAV, hook slice, and clip_specs.")
