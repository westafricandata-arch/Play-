# ==== BATCH MODE: generate every shot of the episode, then join them (no UI) ====
import json
import urllib.request
from PIL import Image as _PILImage
ASSET_URL = "https://raw.githubusercontent.com/westafricandata-arch/play-/cocody-assets/"


def _asset(name):
    path = os.path.join(WORK_DIR, "assets_" + name)
    if not os.path.exists(path):
        for attempt in range(5):
            try:
                urllib.request.urlretrieve(ASSET_URL + name, path)
                break
            except Exception as e:
                print(f"  retry download {name}: {e}")
                time.sleep(10)
    return path


EP = json.load(open(_asset("shots.json"), encoding="utf-8"))
I2V = EP.get("mode") == "i2v"
CHARS = {} if I2V else {k: _PILImage.open(_asset(v)).convert("RGB") for k, v in EP["characters"].items()}
DESCS = EP.get("descriptions", {})
clips = []
total_shots = len(EP["shots"])
for number, shot in enumerate(EP["shots"], start=1):
    names = shot.get("subjects", [])
    images = [CHARS[n] for n in names] + [None] * (4 - len(names))
    descs = [DESCS[n] for n in names] + [""] * (4 - len(names))
    start = _PILImage.open(_asset(shot["image"])).convert("RGB") if I2V else None
    print(f"\n########## SHOT {number}/{total_shots} ##########")
    sys.stdout.flush()
    path, status = None, ""
    for attempt in range(2):
        if I2V:
            path, status = generate_video(shot["action"], start, None, shot["duration"],
                                          EP.get("resolution", "480p (recommended)") if attempt == 0 else "480p (recommended)",
                                          "9:16 Portrait", 8, int(shot.get("seed", 1000 + number + attempt)))
        else:
          path, status = generate_msr(shot["action"], images[0], images[1], images[2], images[3],
                                    descs[0], descs[1], descs[2], descs[3], None, None, "", "",
                                    None, "", True, shot["duration"], EP.get("resolution", "480p (faster)"),
                                    "9:16 Portrait", bool(EP.get("hd_refine", False)), 8, int(shot.get("seed", 1000 + number + attempt)))
        print(status)
        sys.stdout.flush()
        if path:
            break
    if path:
        final_name = os.path.join(OUTPUT_DIR, f"shot_{number:02d}.mp4")
        os.replace(path, final_name)
        if shot.get("caption"):
            import glob
            fonts = glob.glob("/usr/share/fonts/**/DejaVuSans-Bold.ttf", recursive=True) + glob.glob("/usr/share/fonts/**/*Bold*.ttf", recursive=True)
            if fonts:
                tmp = final_name.replace(".mp4", "_cap.mp4")
                vf = (f"drawtext=fontfile={fonts[0]}:text='{shot['caption']}':fontcolor=white:fontsize=h/24:"
                      "x=(w-text_w)/2:y=h*0.12:box=1:boxcolor=black@0.45:boxborderw=14:enable='lt(t,2.5)'")
                r = subprocess.run(["ffmpeg", "-y", "-i", final_name, "-vf", vf, "-c:v", "libx264", "-preset", "veryfast",
                                    "-crf", "18", "-c:a", "copy", tmp], capture_output=True)
                if r.returncode == 0 and os.path.exists(tmp):
                    os.replace(tmp, final_name)
                else:
                    print("caption failed:", r.stderr[-300:])
        clips.append(final_name)
list_path = os.path.join(WORK_DIR, "clips.txt")
with open(list_path, "w") as f:
    for c in clips:
        f.write(f"file '{c}'\n")
episode = os.path.join(OUTPUT_DIR, EP.get("episode_name", "episode_01") + ".mp4")
subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", list_path, "-c:v", "libx264", "-preset", "veryfast",
                "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", episode], check=False)
print(f"\n🎬 EPISODE READY: {episode} ({len(clips)}/{total_shots} shots) exists={os.path.exists(episode)}")
sys.stdout.flush()
