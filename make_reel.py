# Builds the hero showreel: 12 shots x 2.8 s (84 frames at 30 fps), hard cuts, silent, looping.
# Each shot is rendered to exactly 84 frames on its own, then the shots are joined, so every cut
# lands on a multiple of 2.8 s and the page's counter can follow video.currentTime.
# Usage (from the repo root):
#   python3 make_reel.py . assets/reel/reel-1280.mp4 1280 28
#   python3 make_reel.py . assets/reel/reel-854.mp4 854 29
# then refresh the fallback stills (assets/reel/shot-NN.jpg) from the middle frame of each shot.
import os, subprocess, sys, tempfile
repo, out, W, crf = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
H = W * 9 // 16; FPS = 30; SEG = 2.8; N = round(SEG * FPS)
F = repo + "/assets/films/"; M = repo + "/assets/perf/mstock-films/"; P = repo + "/assets/posters/"
SHOTS = [  # (kind, source, start | (start, length) | camera move); windows sit between the films' own cuts
    ("slow",  M + "smart-portfolios.mp4", (1.52, 2.42)),   # take is 2.44 s: stretched to 2.8 s
    ("clip",  F + "sarvam-vision-2-1.mp4", 10.8),
    ("still", P + "-KFeN_snxTq.jpg", "in"),
    ("clip",  F + "cred-indusind-card.mp4", 5.0),
    ("clip",  M + "margin-position.mp4", 2.0),
    ("still", P + "Ue5FrWQ22dv.jpg", "out"),
    ("clip",  F + "cred-indusind-card.mp4", 13.6),
    ("still", P + "CfjDPnZeIzE.jpg", "in"),
    ("clip",  M + "research-calls.mp4", 1.2),
    ("clip",  F + "sarvam-vision-2-1.mp4", 25.8),
    ("still", P + "Em7TeX2SqTn.jpg", "out"),
    ("slow",  F + "cred-indusind-card.mp4", (26.35, 2.4)),  # card, then the rise into the phone (after the lens opens)
]
fit = f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1"
tmp = tempfile.mkdtemp(dir=os.path.dirname(os.path.abspath(out)))
parts = []
for i, (kind, src, how) in enumerate(SHOTS):
    part = os.path.join(tmp, f"{i:02d}.mp4"); parts.append(part)
    if kind == "clip":
        inp = ["-ss", str(how), "-i", src]; vf = f"fps={FPS},{fit}"
    elif kind == "slow":   # motion interpolation: smooth slow motion, no repeated frames
        st, ln = how
        inp = ["-ss", str(st), "-t", str(ln), "-i", src]
        vf = f"{fit},setpts=PTS*{SEG/ln:.5f},minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:vsbmc=1,tpad=stop_mode=clone:stop_duration=1"
    else:                  # still: upscale 4x first so zoompan's integer steps don't jitter
        inp = ["-loop", "1", "-i", src]
        z = f"1+0.12*on/{N}" if how == "in" else f"1.12-0.12*on/{N}"
        vf = (f"scale={W*4}:{H*4}:force_original_aspect_ratio=increase:flags=lanczos,crop={W*4}:{H*4},"
              f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},setsar=1")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-vf", vf + ",format=yuv420p", "-frames:v", str(N), "-an",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-r", str(FPS), part], check=True)
    got = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries",
                          "stream=nb_read_frames", "-of", "csv=p=0", part], capture_output=True, text=True).stdout.strip()
    assert got == str(N), f"shot {i + 1} has {got} frames, not {N}"
lst = os.path.join(tmp, "list.txt")
open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-an", "-c:v", "libx264", "-preset", "slow",
                "-crf", crf, "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", str(FPS), "-g", str(N), "-keyint_min", str(N),
                "-sc_threshold", "0", "-movflags", "+faststart", out], check=True)
for p in parts + [lst]: os.remove(p)
os.rmdir(tmp)
