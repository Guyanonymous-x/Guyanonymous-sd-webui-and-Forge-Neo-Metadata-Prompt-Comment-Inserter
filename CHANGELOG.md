# Changelog — Prompt Comment Inserter (sd-webui extension)

Each released version is frozen in its own folder under `!release/` (v1, v2, v3 … whole numbers only).

## v2 — 2026-11-06
- Fixed: the "Enable by default" setting and default comment didn't take effect, because the WebUI restores the txt2img / img2img controls from its saved UI layout. The setting is now **Always on** and is read at generation time, so it works without opening the section.
- If the comment box is empty, the default comment from Settings is used.
- New: a short status line in the console for each generation (on/off, and how many files got the comment), plus a "loaded" line at startup. Can be turned off in Settings.

## v1 — 2026-11-06
- First release.
- Adds a **Prompt Comment Inserter** section to txt2img and img2img: on/off, comment text, and position (end or start of the prompt).
- Writes the comment as `#` lines into the prompt saved in each image's metadata, after generation, so it never affects the result.
- Covers auto-saved images, the Save button, the generation info in the UI, gallery downloads and grids.
- Settings page for defaults: enabled by default, default comment, default position, include grids.
- Doesn't add the comment twice, and leaves Extras-tab images alone.
- Compatible with Forge Neo, Forge / Forge Classic, reForge and Automatic1111 1.6+.
