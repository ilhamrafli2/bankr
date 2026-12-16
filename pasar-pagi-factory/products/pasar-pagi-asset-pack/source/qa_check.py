"""QA: verify exports, GLB headers, sizes; build release zip; write QA_REPORT.md.
Run after build_pack.py + make_contact_sheet.py + README.md/LICENSE.txt exist."""
import os, json, zipfile, struct
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARENT = os.path.dirname(ROOT)
ZIP_PATH = os.path.join(PARENT, "pasar-pagi-asset-pack.zip")

def human(n):
    for u in ("B", "KB", "MB", "GB"):
        if n < 1024 or u == "GB":
            return f"{n:.1f} {u}" if u != "B" else f"{n} B"
        n /= 1024

def glb_ok(path):
    with open(path, "rb") as f:
        head = f.read(12)
    if len(head) < 12 or head[:4] != b"glTF":
        return False, "bad magic"
    version, length = struct.unpack("<II", head[4:12])
    actual = os.path.getsize(path)
    return (version == 2 and length == actual), f"v{version} declared={length} actual={actual}"

stats = json.load(open(os.path.join(ROOT, "source", "build_stats.json")))
props = sorted(stats["props"].keys())
lines, failures = [], []

def check(cond, msg):
    lines.append(f"- [{'PASS' if cond else 'FAIL'}] {msg}")
    if not cond:
        failures.append(msg)

glb_dir = os.path.join(ROOT, "exports", "glb")
obj_dir = os.path.join(ROOT, "exports", "obj")
glbs = sorted(f for f in os.listdir(glb_dir) if f.endswith(".glb"))
objs = sorted(f for f in os.listdir(obj_dir) if f.endswith(".obj"))
mtls = sorted(f for f in os.listdir(obj_dir) if f.endswith(".mtl"))
check(len(props) >= 36, f"Prop count {len(props)} >= 36")
check(glbs == [p + ".glb" for p in props], f"Per-prop GLB files: {len(glbs)} (one per prop)")
check(objs == [p + ".obj" for p in props], f"Per-prop OBJ files: {len(objs)} (one per prop), MTL files: {len(mtls)}")
bad = [g for g in glbs if not glb_ok(os.path.join(glb_dir, g))[0]]
check(not bad, f"All {len(glbs)} GLB headers valid (magic 'glTF', v2, length matches file size)" + (f"; bad: {bad}" if bad else ""))
empty = [os.path.join(d, f) for d, fs in ((glb_dir, glbs), (obj_dir, objs))
         for f in fs if os.path.getsize(os.path.join(d, f)) == 0]
check(not empty, "No zero-byte export files" + (f"; empty: {empty}" if empty else ""))

combined = os.path.join(ROOT, "exports", "PasarPagi_FullScene.glb")
ok, info = glb_ok(combined) if os.path.exists(combined) else (False, "missing")
check(ok, f"Combined scene GLB present & valid ({info}, {human(os.path.getsize(combined)) if os.path.exists(combined) else '-'})")
fbx = os.path.join(ROOT, "exports", "PasarPagi_FullScene.fbx")
fbx_ok = os.path.exists(fbx) and os.path.getsize(fbx) > 0
if fbx_ok:
    with open(fbx, "rb") as f:
        magic = f.read(21)
    fbx_ok = magic.startswith(b"Kaydara FBX Binary")
check(fbx_ok, f"Combined FBX present with valid binary header ({human(os.path.getsize(fbx)) if os.path.exists(fbx) else 'missing'})")
blend = os.path.join(ROOT, "exports", "blend", "PasarPagi_Source.blend")
check(os.path.exists(blend) and os.path.getsize(blend) > 0,
      f"Blender source .blend present ({human(os.path.getsize(blend)) if os.path.exists(blend) else 'missing'})")

hero = os.path.join(ROOT, "preview", "hero_market_scene.png")
sheet = os.path.join(ROOT, "preview", "contact_sheet_all_props.png")
for path, label, minw in ((hero, "Hero render", 1600), (sheet, "Contact sheet", 1600)):
    if os.path.exists(path):
        im = Image.open(path)
        check(im.width >= minw, f"{label}: {im.width}x{im.height} PNG, {human(os.path.getsize(path))}")
    else:
        check(False, f"{label} missing: {path}")
thumbs = [f for f in os.listdir(os.path.join(ROOT, "preview", "thumbs")) if f.endswith(".png")]
check(len(thumbs) == len(props), f"Per-prop preview thumbnails: {len(thumbs)}")

for doc in ("README.md", "LICENSE.txt"):
    check(os.path.exists(os.path.join(ROOT, doc)), f"{doc} present")

# ---- release zip: exports + preview + README + LICENSE only
if os.path.exists(ZIP_PATH):
    os.remove(ZIP_PATH)
zip_entries = []
with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for sub in ("exports", "preview"):
        for dirpath, _dirs, files in os.walk(os.path.join(ROOT, sub)):
            for f in sorted(files):
                if f.endswith((".blend1", ".pyc")) or f == ".DS_Store":
                    continue
                full = os.path.join(dirpath, f)
                arc = os.path.join("pasar-pagi-asset-pack",
                                   os.path.relpath(full, ROOT))
                z.write(full, arc)
                zip_entries.append(arc)
    for doc in ("README.md", "LICENSE.txt"):
        z.write(os.path.join(ROOT, doc), os.path.join("pasar-pagi-asset-pack", doc))
        zip_entries.append(doc)
with zipfile.ZipFile(ZIP_PATH) as z:
    bad_zip = z.testzip()
check(bad_zip is None, f"Release zip integrity test (testzip) {'ok' if bad_zip is None else 'bad: ' + str(bad_zip)}")
zip_size = os.path.getsize(ZIP_PATH)

total_tris = stats["total_tris_unique_props"]
per_prop = "\n".join(
    f"| {p} | {stats['props'][p]['tris']:,} | "
    f"{stats['props'][p]['dims_m'][0]} × {stats['props'][p]['dims_m'][1]} × {stats['props'][p]['dims_m'][2]} |"
    for p in props)
export_bytes = sum(os.path.getsize(os.path.join(dp, f))
                   for dp, _d, fs in os.walk(os.path.join(ROOT, "exports")) for f in fs)

report = f"""# QA Report — Morning Market Asset Pack

Generated by `source/qa_check.py` from real files on disk (no estimates).

## Summary
- Props: **{len(props)}** unique low-poly props
- Total triangles (unique props, summed): **{total_tris:,}**
- Average triangles per prop: **{total_tris // len(props):,}**
- Exports folder size: **{human(export_bytes)}**
- Release zip: `pasar-pagi-asset-pack.zip` — **{human(zip_size)}**, {len(zip_entries)} entries

## Checks
{chr(10).join(lines)}

## Result
{"ALL CHECKS PASSED" if not failures else "FAILURES: " + "; ".join(failures)}

## Per-prop triangles and dimensions (meters, W × D × H)
| Prop | Triangles | Dimensions |
|---|---:|---|
{per_prop}
"""
with open(os.path.join(ROOT, "QA_REPORT.md"), "w") as f:
    f.write(report)
print(report.split("## Per-prop")[0])
print("FAILURES:", failures if failures else "none")
