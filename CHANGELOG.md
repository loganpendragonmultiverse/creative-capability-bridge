# Changelog

## [1.8.0] - 2027-01-01

- Rehearse upgrades with disposable Blender, GIMP and Inkscape fixtures. Record installed versions and native check results.
- Compare a saved snapshot with the current environment in a local HTML report. Review changed pixels in the Inkscape card alongside adapter results and recovery guidance.

## [1.7.0] - 2026-12-16

- Support cryptography 50 and 51.

- Add read-only pipeline preflight with ordered per-step diagnostics, input dependency checks and output and receipt collision detection.
- Check pipeline paths before execution writes its first file, and disallow step IDs that could escape the receipt directory.

## 1.6.1 — 2026-10-23

- Correct GIMP batch termination, null save options and offset-list inspection; preserve omitted position axes.
- Convert protocol hex colors to native RGBA components, retaining alpha through saved XCF inspection.
- Resolve explicit GIMP font resources without silent fallback and use the context font by default.
- Inspect saved XCF text and identifiers without tab/newline delimiter ambiguity.
- Require a separate real GIMP saved-document acceptance gate, and separate exact measured versions from support targets.
- Refresh supported-adapter, existing PNG-export and native-verification boundaries without adding new adapters.

## 1.6.0 - 2026-10-15

- Add a separate strict SVG-to-PNG export contract with read-only preflight, a restricted static SVG subset, bounded dimensions and source/output hash receipts.
- Stage and structurally verify PNG output, refuse collisions atomically and preserve inputs; existing native document-plan protocol remains unchanged.

All notable changes follow [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and Semantic Versioning.

## 1.5.0 - 2026-09-30

- Add `ccb preflight` for input hashes, output/receipt collisions, font-file availability, target lifecycles, and optional policy or document inspection.
- Add `ccb compare-plans` for metadata fields, added/removed/changed operation fields, and operation order without printing raw parameter values or file paths.
- Add validated local JSON plan import and operation editing/reordering/removal to the reference builder.
- Add target-order review and bounded session Undo/Redo; preserve coordinate metadata through builder edits.
- Keep execution explicit and preserve existing inputs and outputs during review.

## [1.4.0] - 2026-09-22

Add portable font mappings with missing-font diagnostics, transform/pivot fixture generation and version-scoped conformance evidence.

The fonts command maps requested families per adapter, reports missing/unmapped families, accepts an optional operator-supplied family inventory, and writes a new resolved plan only when no blocking findings remain. Blender mappings use validated local TTF/OTF files through font_file and actually load the font; file presence alone is not a rendering claim. The fixture generator writes 12 transform cases plus 12 round-trip plans with explicit adapter-specific pivot semantics. conformance-matrix records exact observed application versions, separates contract-only/native-smoke/document-adapter evidence, and verifies Blender transform round-trips when available. CI requires real Blender transforms/font loading and Inkscape rendering, then uploads the measured version matrix. GIMP native semantic acceptance remains unverified when unavailable. Sources are preserved and existing output files are refused.

```shell
ccb fonts plan.json --map font-map.json --inventory installed-families.json --output mapped-plan.json
ccb conformance-fixtures new-fixtures
ccb conformance-matrix --native --output new-version-matrix.json
```

## [1.3.1] - 2026-08-06

### Security

- Updated the runtime dependency to `cryptography` 50.x, the first release line patched for
  CVE-2026-69247. Creative Capability Bridge uses Ed25519 signing rather than the affected PKCS#7
  decryption APIs, but no longer permits installation with the vulnerable 48.x release line.

## [1.3.0] - 2026-07-26

### Added

- Semantic before/after document comparison for object additions, removals, and changed properties.
- Transactional execution through inspected temporary outputs, atomic destination placement, and retained rollback backups when replacing an existing output.
- Stable operation IDs and tags, selective `--only`, `--skip`, and `--from` execution, hash-bound checkpoint state, and safe resume.
- Reusable adapter conformance checks with optional native fixture execution.
- Coordinate normalization for pixels, points, physical units, Blender units, origins, Y-axis direction, and rotation direction.
- GIMP 3 Script-Fu adapter for XCF text and transform operations plus read-only layer inspection.
- Versioned policy profiles for adapter, capability, path, size, receipt, inspection, replacement, and signed-bundle controls.
- Versioned dependency-aware multi-document pipelines with cycle and missing-dependency rejection.
- Optional Ed25519 key generation and signatures for bundle manifests and execution receipts.

### Changed

- Execution now uses a transaction boundary by default while retaining version 1 plan compatibility.
- Capability negotiation, inspection, diagnostics, and documentation now include GIMP 3.
- The Python package now depends on `cryptography` for optional asymmetric signatures.

## [1.2.0] - 2026-07-26

### Added

- Semantic plan linting for operation order, duplicate creation, and target existence, with optional read-only document inspection.
- Verified bundle extraction into a new destination with path, length, hash, and collision guards.
- Receipt verification that re-hashes recorded inputs and outputs to report missing files or drift.

### Changed

- Replaced generic wording with specific execution-summary language.

## [1.1.0] - 2026-07-26

### Added

- Read-only SVG and Blender document inspection with target, text, font, and transform reporting.
- Clear execution summaries covering file effects, targets, requirements, and approximations.
- Hash-verified portable project bundles with optional assets, license notes, and fallback fonts.
- Opt-in JSON execution receipts and deterministic receipt comparison.
- Adapter-neutral intent plans, exact/approximate/unsupported compatibility reports, and safe retargeting.

### Changed

- Capability manifests now publish tested native-application version ranges.
- Project documentation and browser reference page now describe the complete portable workflow and its limits.

## [1.0.0] - 2026-07-22

### Added

- Versioned JSON capability-plan protocol with strict validation and source-preserving output rules.
- Blender background-Python adapter for text creation, text updates, transforms, materials, and `.blend` output.
- Inkscape SVG document adapter with optional native CLI preview rendering.
- Machine-readable capability manifests, validation, preview, execution, and environment-diagnostic commands.
- Local browser plan builder with downloadable plans and a public research roadmap.
- Cross-platform core CI, native Ubuntu adapter smoke tests, CodeQL, dependency audits, release builds, and project-specific documentation.

[1.4.0]: https://github.com/loganpendragonmultiverse/creative-capability-bridge/releases/tag/v1.4.0
[1.3.0]: https://github.com/loganpendragonmultiverse/creative-capability-bridge/releases/tag/v1.3.0
[1.2.0]: https://github.com/loganpendragonmultiverse/creative-capability-bridge/releases/tag/v1.2.0
[1.1.0]: https://github.com/loganpendragonmultiverse/creative-capability-bridge/releases/tag/v1.1.0
[1.0.0]: https://github.com/loganpendragonmultiverse/creative-capability-bridge/releases/tag/v1.0.0
