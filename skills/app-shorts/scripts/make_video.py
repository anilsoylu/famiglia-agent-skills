#!/usr/bin/env python3
"""Join clips into one 1080x1920 MP4, burn in subtitles, set the loudness and measure the result.

  python3 make_video.py --clip hook.mp4 --clip screen.mov@2.5-9 --srt subs.srt --out post.mp4
  python3 make_video.py --clip film.mp4 --audio voice.wav --music bed.wav --out post.mp4

--clip   a video, optionally cut with @start-end in seconds. Clips that aren't 9:16 sit on a blurred copy of themselves.
--audio  replaces the clips' own sound (a voiceover). --music plays under it, 18 dB down.
--srt    subtitles timed to the finished video, kept clear of the platform's buttons and caption.
Needs ffmpeg with libass.
"""
import argparse, json, re, shutil, subprocess, sys, tempfile
from pathlib import Path

LOUD = "I=-14:TP=-1.5:LRA=11"
STYLE = "FontName=Arial,Bold=1,Fontsize=13,Outline=1.6,Shadow=0,MarginV=72,MarginL=20,MarginR=36,Alignment=2"  # libass scales from 288 lines


def ff(args, cwd=None):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-y", *args], capture_output=True, text=True, cwd=cwd)
    if r.returncode:
        sys.exit("ffmpeg failed:\n" + "\n".join(r.stderr.strip().splitlines()[-4:]))
    return r.stderr


def parse_clip(spec):
    m = re.fullmatch(r"(.+)@([\d.]+)-([\d.]+)", spec)
    path, start, end = (m[1], float(m[2]), float(m[3])) if m else (spec, None, None)
    if m and start >= end:
        raise ValueError(f"{spec}: the end must come after the start")
    if not Path(path).is_file():
        raise ValueError(f"no such clip: {path}")
    return str(Path(path).resolve()), start, end


def seconds(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], capture_output=True, text=True)
    return float(r.stdout or 0)


def has_audio(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", path], capture_output=True, text=True)
    return bool(r.stdout.strip())


def first_pass(text):
    return json.loads(text[text.rindex("{"):text.rindex("}") + 1])


def measure(text):
    tail = text[text.rindex("Summary:"):]
    return float(re.search(r"I:\s+(-?[\d.]+|-inf)", tail)[1]), float(re.search(r"Peak:\s+(-?[\d.]+|-inf)", tail)[1])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--clip", action="append", required=True)
    for a in ("--srt", "--audio", "--music"):
        ap.add_argument(a)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    try:
        clips = [parse_clip(c) for c in a.clip]
    except ValueError as e:
        sys.exit(str(e))
    for f in (a.srt, a.audio, a.music):
        if f and not Path(f).is_file():
            sys.exit(f"no such file: {f}")
    with tempfile.TemporaryDirectory(prefix="app-shorts-") as tmp:
        parts = []
        for i, (path, start, end) in enumerate(clips):
            cut = ["-ss", str(start), "-t", str(end - start)] if start is not None else []
            sound = has_audio(path)
            ff([*cut, "-i", path, *([] if sound else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]), "-filter_complex",
                "[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=40,eq=brightness=-0.15[bg];"
                f"[b]scale=1080:1920:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,fps={a.fps},setsar=1,format=yuv420p[v]",
                "-map", "[v]", "-map", "0:a:0" if sound else "1:a", "-ac", "2", "-ar", "48000", "-c:v", "libx264", "-crf", "16", "-preset", "veryfast",
                "-c:a", "pcm_s16le", "-shortest", f"{tmp}/{i}.mov"])
            parts.append(f"file '{i}.mov'")
        Path(tmp, "list.txt").write_text("\n".join(parts))
        ff(["-f", "concat", "-i", "list.txt", "-c", "copy", "joined.mov"], cwd=tmp)
        length = seconds(f"{tmp}/joined.mov")
        voice = str(Path(a.audio).resolve()) if a.audio else "joined.mov"
        silent = not (a.audio or a.music or any(has_audio(c[0]) for c in clips))
        graph = "[0:a]aresample=48000,apad[m]"
        inputs = ["-i", voice]
        if a.music:
            inputs += ["-stream_loop", "-1", "-i", str(Path(a.music).resolve())]
            graph = f"[0:a]aresample=48000,apad[x];[1:a]aresample=48000,volume=-18dB,afade=t=out:st={max(0, length - 1):.2f}:d=1[y];[x][y]amix=inputs=2:normalize=0[m]"
        ff([*inputs, "-filter_complex", graph, "-map", "[m]", "-t", f"{length:.3f}", "-ac", "2", "mix.wav"], cwd=tmp)
        video = ["-c:v", "copy"]
        if a.srt:
            shutil.copy(a.srt, f"{tmp}/s.srt")
            video = ["-vf", f"subtitles=s.srt:force_style='{STYLE}'", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p"]
        level = []
        if not silent:
            m = first_pass(ff(["-i", "mix.wav", "-af", f"loudnorm={LOUD}:print_format=json", "-f", "null", "-"], cwd=tmp))
            level = ["-af", f"loudnorm={LOUD}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
                     f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"]
        out = Path(a.out).resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        sound = [] if silent else ["-map", "1:a", *level, "-c:a", "aac", "-b:a", "192k", "-ar", "48000"]
        ff(["-i", "joined.mov", "-i", "mix.wav", "-map", "0:v", *sound, *video, "-movflags", "+faststart", str(out)], cwd=tmp)
    print(f"{out}: {seconds(str(out)):.1f} s")
    if silent:
        print("WARN no sound: add --audio or --music, or pick a sound in the app")
        return
    loud, peak = measure(ff(["-i", str(out), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"]))
    print(f"loudness {loud:.1f} LUFS, true peak {peak:.1f} dBTP")
    if abs(loud + 14) > 2 or peak > -0.5:
        print("WARN outside -14 ±2 LUFS or peak above -0.5: check the source sound")


if __name__ == "__main__":
    main()
