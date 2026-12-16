#!/usr/bin/env python3
"""Operator checks for Game & 3D Asset Factory. Zero-cost, local only.
Validates products, zips, GLB headers, game file; writes data/dashboard.json; logs result.
Never fabricates sales/revenue: reads them from data/state.json only."""
import json, zipfile, pathlib, datetime, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
STATE = ROOT / "data" / "state.json"
DASH = ROOT / "data" / "dashboard.json"
LOG = ROOT / "logs" / "operator.log"

def check_zip(p):
    if not p.exists(): return {"exists": False}
    try:
        with zipfile.ZipFile(p) as z:
            bad = z.testzip()
            return {"exists": True, "bytes": p.stat().st_size, "entries": len(z.namelist()), "corrupt_entry": bad}
    except Exception as e:
        return {"exists": True, "bytes": p.stat().st_size, "error": str(e)}

def check_glbs(d):
    if not d.exists(): return {"count": 0, "valid": 0}
    files = sorted(d.rglob("*.glb"))
    valid = sum(1 for f in files if f.read_bytes()[:4] == b"glTF")
    return {"count": len(files), "valid": valid}

def main():
    state = json.loads(STATE.read_text())
    asset_zip = check_zip(ROOT / "products/pasar-pagi-asset-pack.zip")
    game_zip = check_zip(ROOT / "products/pasar-pagi-game.zip")
    glbs = check_glbs(ROOT / "products/pasar-pagi-asset-pack/exports")
    game_html = ROOT / "products/pasar-pagi-game/index.html"
    previews = sorted(str(p.relative_to(ROOT)) for p in (ROOT / "products").rglob("*.png"))
    problems = []
    for name, z in [("asset-pack", asset_zip), ("game", game_zip)]:
        if z.get("exists") and (z.get("corrupt_entry") or z.get("error")):
            problems.append(f"zip {name} bermasalah: {z}")
    if glbs["count"] and glbs["valid"] != glbs["count"]:
        problems.append(f"GLB tidak valid: {glbs}")
    if game_html.exists() and game_html.stat().st_size < 5000:
        problems.append("index.html game terlalu kecil, curiga belum jadi")
    dash = {
        "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "products_total": len(state["products"]),
        "products": state["products"],
        "asset_pack_zip": asset_zip, "game_zip": game_zip, "glb": glbs,
        "game_html_bytes": game_html.stat().st_size if game_html.exists() else 0,
        "previews": previews,
        "sales_actual": state["sales_actual"],
        "revenue_usd_actual": state["revenue_usd_actual"],
        "cost_idr": state["cost_idr"],
        "visitors_actual": state["visitors_actual"],
        "marketplaces": state["marketplaces"],
        "automation": state["automation"],
        "owner_actions": state["owner_actions"],
        "problems": problems,
        "healthy": not problems,
    }
    DASH.write_text(json.dumps(dash, indent=2, ensure_ascii=False))
    LOG.parent.mkdir(exist_ok=True)
    with LOG.open("a") as f:
        f.write(f"{dash['generated_at']} healthy={dash['healthy']} glb={glbs} asset_zip={asset_zip.get('exists')} game_zip={game_zip.get('exists')} problems={problems}\n")
    print(json.dumps(dash, indent=2, ensure_ascii=False))
    return 0 if dash["healthy"] else 1

if __name__ == "__main__":
    sys.exit(main())
