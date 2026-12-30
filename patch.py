# Patch applied before Step 2: when Step 2 writes run_ltx25.py, the Gradio UI part is replaced by a batch
# that generates every shot of shots.json and joins them into one episode (no UI, no links).
import builtins
import urllib.request

_RAW = "https://raw.githubusercontent.com/westafricandata-arch/play-/cocody-assets/"
_BATCH = urllib.request.urlopen(_RAW + "batch.py").read().decode("utf-8")
_MARK = "# ==== Generation as a background job ===="
_orig_open = builtins.open


class _EngineWriter:
    def __init__(self, f):
        self.f = f

    def write(self, text):
        cut = text.find(_MARK)
        if cut > 0:
            text = text[:cut] + _BATCH
            print("✅ Batch mode installed in run_ltx25.py")
        return self.f.write(text)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.f.close()


def _patched_open(file, mode="r", *args, **kwargs):
    f = _orig_open(file, mode, *args, **kwargs)
    if str(file).endswith("run_ltx25.py") and "w" in mode:
        return _EngineWriter(f)
    return f


builtins.open = _patched_open
print("✅ Patch ready: Step 2 will run the whole episode in batch mode")
