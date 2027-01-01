"""Upgrade rehearsal using local conformance fixtures and a static rendering target."""

from __future__ import annotations

import base64
import hashlib
import json
import tempfile
from html import escape
from pathlib import Path
from typing import Any

from . import __version__
from .conformance_matrix import run_matrix
from .exports import ExportJob, _verify_png, execute_export
from .schema import ADAPTERS, PlanError

CARD = """<svg xmlns="http://www.w3.org/2000/svg" width="400" height="180" viewBox="0 0 400 180">
<rect width="400" height="180" fill="#123648"/>
<g transform="translate(32 30)">
<rect width="336" height="120" rx="9" fill="#caeee7"/>
<circle cx="285" cy="60" r="36" fill="#d14c34"/>
<text x="25" y="64" font-family="DejaVu Sans" font-size="32" fill="#123648">Cc · 128</text>
<path d="M25 80 L218 80" stroke="#123648" stroke-width="2"/>
</g></svg>"""
FIXTURE = hashlib.sha256(CARD.encode()).hexdigest()
GUIDANCE = {
    "blender": "Preserve the original .blend. Review transform origins and rerun text edits in the previously verified Blender build.",
    "gimp": "Keep the original layered XCF. Verify the installed font, target text and layer offsets in GIMP before using transformed copies.",
    "inkscape": "Use an editable SVG copy. Review the system font and native rendering before regenerating PNG files.",
}


def snapshot(executables: dict[str, str]) -> dict[str, Any]:
    matrix = run_matrix(native=True, executables=executables)
    apps: dict[str, dict[str, Any]] = {}
    for row in matrix["applications"]:
        key = row["adapter"]
        verified = row["native_verified"]
        cases = row.get("svg_roundtrip" if key == "inkscape" else "transform_roundtrip")
        if isinstance(cases, dict) and cases.get("passed") is False:
            verified = False
        apps[key] = {
            "version": row.get("application_version") or "unavailable",
            "checks": row["status"],
            "verified": verified,
            "roundtrip": cases.get("passed") if isinstance(cases, dict) else None,
        }
    frame = None
    if apps["inkscape"]["verified"]:
        with tempfile.TemporaryDirectory(prefix="ccb-reference-") as temp:
            directory = Path(temp)
            job = ExportJob(
                directory / "reference.svg",
                directory / "reference.png",
                directory / "receipt.json",
                400,
                180,
            )
            job.source.write_text(CARD, encoding="utf-8")
            try:
                execute_export(job, executables.get("inkscape"))
                frame = base64.b64encode(job.output.read_bytes()).decode("ascii")
            except PlanError:
                apps["inkscape"].update(verified=False, checks="reference-render-failed")
    return {"schema": 1, "fixture": FIXTURE, "bridge": __version__, "apps": apps, "png": frame}


def read_snapshot(path: Path) -> dict[str, Any]:
    try:
        if not path.is_file() or path.stat().st_size > 2_000_000:
            raise ValueError
        data: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
        if (
            not isinstance(data["apps"], dict)
            or not isinstance(data["bridge"], str)
            or data["schema"] != 1
            or data["fixture"] != FIXTURE
            or set(data["apps"]) != set(ADAPTERS)
        ):
            raise ValueError
        for app in data["apps"].values():
            if not isinstance(app["verified"], bool) or not all(
                isinstance(app[k], str) for k in ("version", "checks")
            ):
                raise ValueError
        if data["png"] is not None:
            with tempfile.TemporaryDirectory() as temp:
                target = Path(temp) / "reference.png"
                target.write_bytes(base64.b64decode(data["png"], validate=True))
                _verify_png(target, 400, 180)
        return data
    except (OSError, TypeError, ValueError, KeyError, AttributeError, RecursionError) as exc:
        raise PlanError("Use a valid matching rehearsal snapshot.") from exc


def table_entry(row: dict[str, Any]) -> str:
    label = str(row["version"]) + " · " + row["checks"]
    if row.get("roundtrip") is not None:
        label += " · round trip " + ("passed" if row["roundtrip"] else "failed")
    return escape(label)


def page(before: dict[str, Any] | None, after: dict[str, Any]) -> str:
    rows = []
    for name in ADAPTERS:
        old = before["apps"][name] if before else None
        new = after["apps"][name]
        state = "Verified" if new["verified"] else "Review"
        if old and old["verified"] and not new["verified"]:
            state = "Regression"
        tip = GUIDANCE[name] if not new["verified"] else "Keep this snapshot for the next upgrade."
        rows.append(
            f"<tr><th>{name}</th><td>{table_entry(old) if old else '—'}</td><td>{table_entry(new)}</td><td><b>{state}</b> · {tip}</td></tr>"
        )
    images = []
    for label, item in (("Before", before), ("After", after)):
        if item and item["png"]:
            images.append(
                f'<figure><img src="data:image/png;base64,{item["png"]}" alt="{label} reference"><figcaption>{label}</figcaption></figure>'
            )
    versions = escape(str(before["bridge"])) + " → " if before else ""
    return (
        f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>CCB upgrade rehearsal</title>
<style>body{{font:16px/1.5 system-ui;color:#143442;background:#f5faf9;max-width:1100px;margin:auto;padding:18px}}
table{{width:100%;border-collapse:collapse}}td,th{{padding:10px;border-bottom:1px solid #99bfc2;text-align:left}}
section{{overflow:auto}}figure{{display:inline-block;margin:5px;max-width:100%}}img,canvas{{max-width:100%}}b{{color:#006155}}</style>
<h1>Upgrade rehearsal</h1><p>Bridge {versions}{escape(str(after["bridge"]))}</p>
<section><table><thead><tr><th>Adapter</th><th>Before</th><th>After</th><th>Decision</th></tr></thead><tbody>{"".join(rows)}</tbody></table></section>
<p>Checks create and inspect disposable reference documents. Blender round trips check transforms. GIMP checks saved text and offsets. SVG round trips use the document adapter.</p>
<h2>Inkscape reference render</h2><p>Compare letter shapes, the baseline, circle and margins. A difference may come from a font or renderer change.</p>
{"".join(images)}
<p id="status">Two matching native reference renders are needed for pixel comparison.</p>
<canvas width="400" height="180" hidden></canvas>"""
        + DIFF
    )


DIFF = """<script>
const imgs=[...document.images],note=document.querySelector('#status');
if(imgs.length===2)Promise.all(imgs.map(i=>i.decode())).then(()=>{
const board=document.querySelector('canvas'),ctx=board.getContext('2d');
const [a,b]=imgs.map(img=>{ctx.clearRect(0,0,400,180);ctx.drawImage(img,0,0);return ctx.getImageData(0,0,400,180).data});
let changed=0;const result=ctx.createImageData(400,180);
for(let j=0;j<a.length;j+=4){
 const same=a[j]===b[j]&&a[j+1]===b[j+1]&&a[j+2]===b[j+2]&&a[j+3]===b[j+3];
 if(!same) changed++;
 result.data.set(same?[18,54,72,255]:[255,171,75,255],j);
}
ctx.putImageData(result,0,0);board.hidden=false;
note.textContent=changed+' of 72,000 pixels changed. Orange marks changed pixels.';
}).catch(()=>{note.textContent='The browser could not decode both reference renders.'});
</script></html>"""


def rehearse(folder: Path, baseline: Path | None, executables: dict[str, str]) -> dict[str, Any]:
    old = read_snapshot(baseline) if baseline else None
    if folder.exists() or folder.is_symlink():
        raise PlanError("Choose a new rehearsal folder.")
    new = snapshot(executables)
    try:
        folder.mkdir()
        for name, body in (
            ("snapshot.json", json.dumps(new, indent=2)),
            ("review.html", page(old, new)),
            ("reference.svg", CARD),
        ):
            with (folder / name).open("x", encoding="utf-8") as out:
                out.write(body)
    except OSError as exc:
        raise PlanError("Unable to write a fresh rehearsal folder.") from exc
    return {"report": str(folder / "review.html"), "apps": new["apps"]}
