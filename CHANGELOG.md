# Changelog — Prompt Comment Inserter (sd-webui extension)

Each released version is frozen in its own folder under `!release/` (v1, v2, v3 … whole numbers only).

## v1 — 2026-11-06
- First release.
- Adds a **Prompt Comment Inserter** section to txt2img and img2img: on/off, comment text, and position (end or start of the prompt).
- Writes the comment as `#` lines into the prompt saved in each image's metadata, after generation, so it never affects the result.
- Covers auto-saved images, the Save button, the generation info in the UI, gallery downloads and grids.
- Settings page for defaults: enabled by default, default comment, default position, include grids.
- Doesn't add the comment twice, and leaves Extras-tab images alone.
- Compatible with Forge Neo, Forge / Forge Classic, reForge and Automatic1111 1.6+.
