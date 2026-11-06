"""
Prompt Comment Inserter - sd-webui extension (v2)
https://github.com/Guyanonymous-x/Guyanonymous-sd-webui-and-Forge-Neo-Metadata-Prompt-Comment-Inserter

Companion to the Prompt Comment Tagger web app:
https://github.com/Guyanonymous-x/Guyanonymous_MetaData_Prompt_Comment_Inserter

Adds your own "# comment" lines to the prompt stored in every generated image
(the "parameters" metadata), after generation is finished.

- The comment never reaches the model: it is added to the saved infotext only,
  after sampling, hires fix and any postprocessing (ADetailer etc.) have run.
- It is written into images saved to disk, images saved with the Save button,
  the generation info shown in the UI, and images downloaded from the gallery.
- Lines starting with # are stripped by A1111 / Forge at generation time, so
  anyone reusing the prompt gets the same result as without the comment.

Works with AUTOMATIC1111 (1.6+), Forge, Forge Classic / Neo and reForge.
"""

import re

import gradio as gr

from modules import script_callbacks, scripts, shared

EXT_NAME = "Prompt Comment Inserter"
VERSION = "v2"
SECTION = ("prompt_comment_inserter", EXT_NAME)
POSITIONS = ["End of prompt", "Start of prompt"]
ATTR = "_prompt_comment_inserter"  # (block, position) stored on the processing object


# ---------------------------------------------------------------------------
# Text helpers (same rules as the Prompt Comment Tagger web app)
# ---------------------------------------------------------------------------

def comment_block(raw: str) -> str:
    """Turn user text into '# ' comment lines (one per non-empty line)."""
    lines = []
    for line in (raw or "").splitlines():
        line = line.strip()
        if not line:
            continue
        lines.append(line if line.startswith("#") else "# " + line)
    return "\n".join(lines)


def positive_end(text: str) -> int:
    """Index where the positive prompt ends inside an infotext string."""
    m = re.search(r"\nNegative prompt:", text)
    if m:
        return m.start()
    if text.startswith("Negative prompt:"):
        return 0
    steps = [m.start() for m in re.finditer(r"\nSteps: ", text)]
    if steps:
        return steps[-1]
    if text.startswith("Steps: "):
        return 0
    return len(text)


def add_comment(text: str, block: str, position: str) -> str:
    """Insert the comment block into the positive prompt of an infotext.
    Returns the text unchanged if the block is empty or already present."""
    if not block or not isinstance(text, str):
        return text
    end = positive_end(text)
    prompt = text[:end]
    if block in prompt:
        return text
    if position == POSITIONS[1]:
        return block + "\n" + text
    sep = "" if prompt == "" or prompt.endswith("\n") else "\n"
    return prompt + sep + block + text[end:]


# ---------------------------------------------------------------------------
# Settings (Settings tab > Prompt Comment Inserter)
# ---------------------------------------------------------------------------

def on_ui_settings():
    shared.opts.add_option("pci_enabled_default", shared.OptionInfo(
        False, "Always on: add the default comment to every image, even when the section on txt2img / img2img is closed",
        section=SECTION))
    shared.opts.add_option("pci_comment_default", shared.OptionInfo(
        "", "Default comment text (each line becomes its own # comment; used when the comment box is empty)",
        gr.Textbox, {"lines": 3}, section=SECTION))
    shared.opts.add_option("pci_position_default", shared.OptionInfo(
        POSITIONS[0], "Position used by Always on", gr.Radio, {"choices": POSITIONS}, section=SECTION))
    shared.opts.add_option("pci_include_grids", shared.OptionInfo(
        True, "Also add the comment to grid images", section=SECTION))
    shared.opts.add_option("pci_log", shared.OptionInfo(
        True, "Print a short status line to the console for each generation", section=SECTION))


script_callbacks.on_ui_settings(on_ui_settings)


def _opt(name, default):
    try:
        return getattr(shared.opts, name, default)
    except Exception:
        return default


def _log(msg):
    if _opt("pci_log", True):
        print(f"[{EXT_NAME}] {msg}", flush=True)


# ---------------------------------------------------------------------------
# Script (accordion under txt2img / img2img)
# ---------------------------------------------------------------------------

try:
    from modules.ui_components import InputAccordion  # A1111 1.7+, Forge, Neo
except Exception:  # older webui versions
    InputAccordion = None


class PromptCommentInserter(scripts.Script):
    def title(self):
        return EXT_NAME

    def show(self, is_img2img):
        return scripts.AlwaysVisible

    def ui(self, is_img2img):
        tab = "img2img" if is_img2img else "txt2img"
        default_on = bool(_opt("pci_enabled_default", False))

        if InputAccordion is not None:
            with InputAccordion(default_on, label=EXT_NAME, elem_id=f"{tab}_pci") as enabled:
                comment, position = self._controls(tab)
        else:
            with gr.Accordion(EXT_NAME, open=False):
                enabled = gr.Checkbox(value=default_on, label="Enable", elem_id=f"{tab}_pci_enabled")
                comment, position = self._controls(tab)

        self.infotext_fields = []  # nothing extra in infotext; the comment lives in the prompt
        return [enabled, comment, position]

    def _controls(self, tab):
        comment = gr.Textbox(
            value=_opt("pci_comment_default", ""),
            label="Comment (each line becomes its own # comment)",
            placeholder="made by @yourname",
            lines=2,
            elem_id=f"{tab}_pci_comment",
        )
        default_pos = _opt("pci_position_default", POSITIONS[0])
        position = gr.Radio(
            choices=POSITIONS,
            value=default_pos if default_pos in POSITIONS else POSITIONS[0],
            label="Where in the prompt",
            elem_id=f"{tab}_pci_position",
        )
        gr.HTML(
            "<p style='opacity:.75;font-size:.9em;margin:0'>Added to the saved image metadata only, after generation. "
            "It never changes what is generated.</p>"
        )
        return comment, position

    def process(self, p, enabled=False, comment="", position=POSITIONS[0], *args):
        always_on = bool(_opt("pci_enabled_default", False))
        text = comment if isinstance(comment, str) and comment.strip() else _opt("pci_comment_default", "")
        if not enabled and always_on:
            position = _opt("pci_position_default", POSITIONS[0])
        if position not in POSITIONS:
            position = POSITIONS[0]
        block = comment_block(text) if (enabled or always_on) else ""
        setattr(p, ATTR, (block, position) if block else None)
        setattr(p, ATTR + "_saved", 0)

        if block:
            n = block.count("\n") + 1
            _log(f"on: adding {n} comment line{'s' if n > 1 else ''} at the {position.split()[0].lower()} of the prompt")
        elif enabled or always_on:
            _log("on, but the comment is empty: type a comment in the section, or set a default comment in Settings")
        else:
            _log("off for this generation (open the Prompt Comment Inserter section, or turn on Always on in Settings)")

    def postprocess(self, p, processed, enabled=False, comment="", position=POSITIONS[0], *args):
        """Update what the UI shows and what gallery downloads / the Save button use."""
        state = getattr(p, ATTR, None)
        if not state:
            return
        block, position = state
        include_grids = bool(_opt("pci_include_grids", True))
        grid_count = getattr(processed, "index_of_first_image", 0) or 0

        infotexts = getattr(processed, "infotexts", None)
        if isinstance(infotexts, list):
            processed.infotexts = [
                t if (i < grid_count and not include_grids) else add_comment(t, block, position)
                for i, t in enumerate(infotexts)
            ]
        if isinstance(getattr(processed, "info", None), str):
            processed.info = add_comment(processed.info, block, position)

        for i, img in enumerate(getattr(processed, "images", None) or []):
            if i < grid_count and not include_grids:
                continue
            info = getattr(img, "info", None)
            if isinstance(info, dict) and isinstance(info.get("parameters"), str):
                info["parameters"] = add_comment(info["parameters"], block, position)

        _log(f"done: comment written to {getattr(p, ATTR + '_saved', 0)} saved file(s) and {len(processed.infotexts or [])} gallery image(s)")


# ---------------------------------------------------------------------------
# Saving to disk (auto-save during generation, and the Save button)
# ---------------------------------------------------------------------------

def on_before_image_saved(params):
    p = getattr(params, "p", None)
    state = getattr(p, ATTR, None) if p is not None else None
    if not state:
        return
    block, position = state

    pnginfo = getattr(params, "pnginfo", None)
    if not isinstance(pnginfo, dict):
        return
    info = pnginfo.get("parameters")
    if not isinstance(info, str):
        return
    if not _opt("pci_include_grids", True) and _is_grid(params):
        return
    pnginfo["parameters"] = add_comment(info, block, position)
    try:
        setattr(p, ATTR + "_saved", getattr(p, ATTR + "_saved", 0) + 1)
    except Exception:
        pass


def _is_grid(params):
    name = str(getattr(params, "filename", "") or "")
    return "grid-" in name.replace("\\", "/").rsplit("/", 1)[-1]


script_callbacks.on_before_image_saved(on_before_image_saved)
print(f"[{EXT_NAME}] {VERSION} loaded", flush=True)
