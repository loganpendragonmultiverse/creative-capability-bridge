# Development guide

## Product boundary

Creative Capability Bridge v1 proves that shared, explicit creative intents can be validated and translated through application-specific adapters. It is not a universal GUI, a UI automation recorder, an AI agent, or a promise that unlike application concepts are equivalent.

Protocol changes require examples, adapter conformance tests, compatibility notes, and a clear failure mode for unsupported applications. Prefer capability negotiation over adapter conditionals in the interface.

## Setup and checks

```bash
python -m venv .venv
# activate the environment
python -m pip install -e ".[dev]"
python -m pip install --upgrade pip
ruff format --check .
ruff check .
mypy src tests
pytest
python -m pip_audit
npm test
npm run check
npm run build
python -m build
```

Native tests are opt-in locally because Blender, Inkscape, and GIMP are large external applications:

```bash
CCB_REQUIRE_NATIVE=1 pytest tests/test_native.py
```

GitHub CI installs Blender and Inkscape on Ubuntu and requires those native smoke tests. A separate GIMP job builds the isolated tools/native-gimp.Dockerfile environment and requires CCB_REQUIRE_GIMP=1 pytest tests/test_gimp_native.py --no-cov.

GIMP 3 conformance can also be reproduced against an installed build:

```bash
ccb conformance gimp --native
```

## Adapter rule

An adapter must preserve the input, refuse an existing output by default, expose a manifest, report unsupported fields before launching the application, avoid arbitrary shell evaluation, enforce timeouts, and prove semantic results with fixtures. See `docs/adapter-authoring.md`.

## Releases

Update version metadata, changelog, compatibility documentation, README claims, examples, release assets, repository description/topics, and the Forge catalog together. Tags use `vMAJOR.MINOR.PATCH`.

## Version 1.4.0: reviewed improvements

Add portable font mappings with missing-font diagnostics, transform/pivot fixture generation and version-scoped conformance evidence.

The fonts command maps requested families per adapter, reports missing/unmapped families, accepts an optional operator-supplied family inventory, and writes a new resolved plan only when no blocking findings remain. Blender mappings use validated local TTF/OTF files through font_file and actually load the font; file presence alone is not a rendering claim. The fixture generator writes 12 transform cases plus 12 round-trip plans with explicit adapter-specific pivot semantics. conformance-matrix records exact observed application versions, separates contract-only/native-smoke/document-adapter evidence, and verifies Blender transform round-trips when available. CI requires real Blender transforms/font loading and Inkscape rendering, then uploads the measured version matrix. GIMP native semantic acceptance remains unverified when unavailable. Sources are preserved and existing output files are refused.

```shell
ccb fonts plan.json --map font-map.json --inventory installed-families.json --output mapped-plan.json
ccb conformance-fixtures new-fixtures
ccb conformance-matrix --native --output new-version-matrix.json
```

## Version 1.5.0: plan review and queue editing

Add read-only execution preflight and value-free semantic comparisons between two plans. The reference builder imports validated local JSON plans, retains coordinate metadata, reviews target order, edits/reorders/removes queued operations, and offers bounded session Undo/Redo. Existing output refusal, transactional execution, protocol version 1, and native adapter behavior are retained.


## 1.6.0 bounded export

Keep export-contract version 1 separate from document-plan version 1. Test strict fields, restricted SVG, safe destinations, renderer failures/timeouts, structural PNG checks, source drift, collision races and receipts. Require real Inkscape export in native CI before release; a mocked renderer does not establish visual fidelity.

Validation: 137 automated tests pass locally with four native tests skipped and 90.70% branch coverage. The complete GitHub platform matrix, dependency audit, CodeQL and real Blender/Inkscape native smoke pass. Independent review and recheck found no remaining actionable findings, including named dangling-symlink destination refusal. Native smoke establishes the fixture export and structural receipt checks, not arbitrary SVG support or pixel fidelity.

## 1.6.1 native boundaries

Keep historical measured matrices unchanged. Manifests list exact measured versions separately from target ranges. Require real saved-XCF text creation/update, Unicode inspection, partial-axis translation, measured nonuniform scale, source preservation and failure guards. Record exact GIMP/package/image versions. The GIMP fixture does not establish rotation accuracy, raster fidelity, arbitrary layer-tree support, or native Windows/macOS compatibility.

## 1.7.0 multi-document pipeline review

Preflight builds the declared file graph and reports deferred evidence for generated inputs. Execution checks the full file graph before starting. Native execution retains per-step transactions, so completed steps are available if later native work fails.

## 1.7.0 verification

Check pipeline preflight and collisions with pytest and run npm test for the site.

## 1.8.0 upgrade rehearsals

Keep disposable native checks in the conformance matrix. The rehearsal module records application versions, validates the baseline and writes an offline report. When changing the SVG reference fixture, treat the resulting fixture hash as a compatibility boundary. Keep original documents outside the rehearsal directory.
