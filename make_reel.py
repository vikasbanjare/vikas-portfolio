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
# framing: the hero's name and buttons sit bottom-left and the menu top-right, so ads are cropped past their
# burned-in logo and small print, and Sarvam's plain-background shots are moved up and right of the words.
AD = "crop=iw*0.83:ih*0.83:iw*0.02:ih*0.05"
def framing(fr):
    if not fr: return ""
    if isinstance(fr, str): return fr + ","
    size, x, y = fr                       # shrink, place, and extend the edge pixels to fill the frame
    w, h, l, t = 2*round(W*size/2), 2*round(H*size/2), 2*round(W*x/2), 2*round(H*y/2)
    return (f"scale={w}:{h}:flags=lanczos,pad={W}:{H}:{l}:{t},"
            f"fillborders=left={l}:right={W-w-l}:top={t}:bottom={H-h-t}:mode=smear,")
SHOTS = [  # (kind, source, start | (start, length) | camera move, framing); windows sit between the films' own cuts
    ("slow",  M + "smart-portfolios.mp4", (1.52, 2.42), AD),   # take is 2.44 s: stretched to 2.8 s
    ("clip",  F + "sarvam-vision-2-1.mp4", 10.8, (0.62, 0.36, 0.03)),
    ("still", P + "-KFeN_snxTq.jpg", "in"),
    ("clip",  F + "cred-indusind-card.mp4", 5.0),
    ("clip",  M + "margin-position.mp4", 4.2, AD),
    ("still", P + "Ue5FrWQ22dv.jpg", "out"),
    ("clip",  F + "cred-indusind-card.mp4", 13.6),
    ("still", P + "CfjDPnZeIzE.jpg", "in", "crop=iw*0.86:ih*0.86:iw*0.05:ih*0.14"),
    ("clip",  M + "research-calls.mp4", 1.2, AD),
    ("clip",  F + "sarvam-vision-2-1.mp4", 25.8, (0.8, 0.2, 0.0)),
    ("still", P + "Em7TeX2SqTn.jpg", "out", "crop=iw*0.84:ih*0.84"),
    ("slow",  F + "cred-indusind-card.mp4", (26.35, 2.4)),  # card, then the rise into the phone (after the lens opens)
]
fit = f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1"
tmp = tempfile.mkdtemp(dir=os.path.dirname(os.path.abspath(out)))
parts = []
for i, (kind, src, how, *fr) in enumerate(SHOTS):
    fr = framing(fr[0] if fr else None)
    part = os.path.join(tmp, f"{i:02d}.mp4"); parts.append(part)
    if kind == "clip":
        inp = ["-ss", str(how), "-i", src]; vf = f"fps={FPS},{fr}{fit}"
    elif kind == "slow":   # motion interpolation: smooth slow motion, no repeated frames
        st, ln = how
        inp = ["-ss", str(st), "-t", str(ln), "-i", src]
        vf = f"{fr}{fit},setpts=PTS*{SEG/ln:.5f},minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:vsbmc=1,tpad=stop_mode=clone:stop_duration=1"
    else:                  # still: upscale 4x first so zoompan's integer steps don't jitter
        inp = ["-loop", "1", "-i", src]
        z = f"1+0.12*on/{N}" if how == "in" else f"1.12-0.12*on/{N}"
        vf = (f"{fr}scale={W*4}:{H*4}:force_original_aspect_ratio=increase:flags=lanczos,crop={W*4}:{H*4},"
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
