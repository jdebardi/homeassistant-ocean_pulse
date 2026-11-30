# Model releases to review

**Bundled model: [v3.0.0](https://github.com/jdebardi/fisker-ocean-3d-model/releases/tag/v3.0.0).** **1 release(s) need review.**

This is a review list. The tracker never updates the model, renderer or pinned checksum.

A GitHub Action checks daily and can be run from **Actions → Track model releases → Run workflow**. The last successful run shows when the catalogue was checked; this file changes only when its contents change.

| Release | Published (UTC) | Type | Review | Notes |
| --- | --- | --- | --- | --- |
| [v3.1.0](https://github.com/jdebardi/fisker-ocean-3d-model/releases/tag/v3.1.0) | 2026-11-30 | Stable | Needs review |  |

## Review a release

Read the release notes below, then record the decision in [.github/model-release-reviews.json](../.github/model-release-reviews.json). For example: `"v3.1.0": {"decision": "reviewed", "note": "Window integration needs follow-up"}` inside `reviews`. Use `reviewed`, `adopted` or `skipped`; unrecorded releases stay **Needs review**. Adopting a release still requires a separate model/renderer update and validation. The bundled version is read from ASSET-NOTICES.md, so marking a release adopted does not change what is installed.

Regenerate locally with `python3 scripts/update-model-releases.py`. Review decisions live outside this generated page and survive future checks.

## Upstream release notes

The following notes are quoted from the model releases for review.

### v3.1.0

[View original release](https://github.com/jdebardi/fisker-ocean-3d-model/releases/tag/v3.1.0)

> # v3.1.0 — Opening windows
> 
> Seven independently opening panes are now included: four door windows, both rear quarter “doggy” windows and the hatch glass. Their frames stay in place, and the exposed glass retracts into its seals without hidden panes crossing the body or cabin.
> 
> - Standard and lightweight GLBs, editable Blender source and updated interactive viewer.
> - Smooth windscreen/hatch glazing with straight borders and enclosed black hatch side frames.
> - Standard glTF Window_Stow morph guides paired with local sliding controls. **Integrations must apply both the translation and matching morph weight.**
> - Seven preview sliders, Lower all windows, Close windows and California Mode.
> - New Kotlin window controller, tests, model metadata and generic LLM/platform integration instructions.
> - Updated continuous 30-second showcase: windows open/close, doors, hatch, roof, retracting handles, lighting, solar capture, Blue Planet / Night Drive / Great White and F3a / F6 wheels. No labels; Great White ending retained.
> 
> [Watch the showcase](https://ocean-digital-twin-preview-jdb.zhamp-7133.chatgpt.site/showcase.html) · [Try the interactive preview](https://ocean-digital-twin-preview-jdb.zhamp-7133.chatgpt.site/)
> 
> Download and extract the complete ZIP, then follow README.md. For an LLM-assisted integration, start with AGENTS.md and docs/WINDOWS.md. Individual GLBs, MP4 and release checksums are also attached. Runtime contract remains 2.0 with an additive windows capability.
> 
> Both GLBs pass Khronos validation with zero errors and warnings. Seven-pane motion/hierarchy, straight borders and 101-position travel checks pass for both variants. No native-engine or Orange Pi / ROCK device benchmarks are claimed. The new Kotlin source and smoke test are supplied; a Kotlin compiler was unavailable locally.
> 
> Based on [Fisker Ocean (low-poly) by LagzDesign](https://sketchfab.com/3d-models/fisker-ocean-low-poly-f506bfe876864c04b68bdfc59070739a), CC BY 4.0. Model/media/prose: CC BY 4.0. Project software: MIT. See LICENSE.md and ATTRIBUTION.md.

