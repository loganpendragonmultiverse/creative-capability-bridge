"""Local rehearsal safety and portable review reports."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from creative_capability_bridge import rehearsal as r
from creative_capability_bridge.cli import main
from creative_capability_bridge.exports import ExportJob
from creative_capability_bridge.schema import ADAPTERS, PlanError


def matrix(**kwargs: Any) -> dict[str, Any]:
    assert kwargs["native"]
    return {
        "applications": [
            {
                "adapter": name,
                "application_version": "test<1>",
                "status": "native",
                "native_verified": True,
                "svg_roundtrip": {"passed": True},
            }
            for name in ADAPTERS
        ]
    }


def missing(*args: Any) -> None:
    raise PlanError("missing")


def test_reports(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr(r, "run_matrix", matrix)
    monkeypatch.setattr(r, "execute_export", missing)
    folder = tmp_path / "report"
    assert main(["rehearse", str(folder)]) == 1
    snapshot = r.read_snapshot(folder / "snapshot.json")
    assert snapshot["apps"]["inkscape"]["checks"] == "reference-render-failed"
    before = json.loads(json.dumps(snapshot))
    before["apps"]["inkscape"]["verified"] = True
    assert "Regression" in r.page(before, snapshot)
    assert "test&lt;1&gt;" in r.page(None, snapshot)
    assert main(["rehearse", str(folder)]) == 2
    with pytest.raises(PlanError):
        r.read_snapshot(folder / "review.html")
    with pytest.raises(PlanError):
        r.read_snapshot(tmp_path)
    before["apps"]["blender"]["verified"] = "yes"
    invalid = tmp_path / "invalid.json"
    invalid.write_text(json.dumps(before), encoding="utf-8")
    with pytest.raises(PlanError):
        r.read_snapshot(invalid)


def test_png(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    import struct
    import zlib

    def chunk(kind: bytes, raw: bytes) -> bytes:
        return struct.pack(">I", len(raw)) + kind + raw + struct.pack(">I", zlib.crc32(kind + raw))

    def example(job: ExportJob, executable: str | None) -> None:
        head = struct.pack(">IIBBBBB", 400, 180, 8, 2, 0, 0, 0)
        body = zlib.compress(b"\0" * 1201 * 180)
        job.output.write_bytes(
            b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", head) + chunk(b"IDAT", body) + chunk(b"IEND", b"")
        )

    monkeypatch.setattr(r, "run_matrix", matrix)
    monkeypatch.setattr(r, "execute_export", example)
    assert main(["rehearse", str(tmp_path / "one")]) == 0
    assert (
        main(
            [
                "rehearse",
                str(tmp_path / "two"),
                "--baseline",
                str(tmp_path / "one" / "snapshot.json"),
            ]
        )
        == 0
    )
    assert (tmp_path / "two" / "review.html").read_text(encoding="utf-8").count(
        "data:image/png"
    ) == 2
