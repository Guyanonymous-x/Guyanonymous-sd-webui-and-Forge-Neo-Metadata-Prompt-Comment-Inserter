# Prompt Comment Inserter (sd-webui extension)

Automatically adds your own `#` comment lines to the prompt saved inside every image you generate, such as a credit, a note or a link.

Lines starting with `#` are comments: Forge, Forge Neo and Automatic1111 strip them before generating. When someone reuses your prompt, the comment travels along but doesn't change their result.

Works with **Forge Neo**, **Forge / Forge Classic**, **reForge** and **Automatic1111** (1.6 or newer).

## Install

**From URL (recommended):** in the WebUI, open **Extensions → Install from URL**, paste

```
https://github.com/Guyanonymous-x/Guyanonymous-sd-webui-and-Forge-Neo-Metadata-Prompt-Comment-Inserter
```

click **Install**, then restart the WebUI.

**Manually:** download `sd-webui-prompt-comment-inserter-v1.zip` from the [latest release](https://github.com/Guyanonymous-x/Guyanonymous-sd-webui-and-Forge-Neo-Metadata-Prompt-Comment-Inserter/releases/latest), extract it into your WebUI's `extensions` folder, and restart.

## Use

1. On the txt2img or img2img tab, open the **Prompt Comment Inserter** section and tick it to turn it on.
2. Type your comment. Each line becomes its own `# ` line.
3. Choose whether it goes at the end (default) or start of the prompt.
4. Generate as usual.

Example: with the comment `made by Guyanonymous`, an image whose prompt was

```
a cat on a sofa, masterpiece
Negative prompt: blurry, lowres
Steps: 20, Sampler: Euler a, CFG scale: 7, Seed: 123
```

is saved with

```
a cat on a sofa, masterpiece
# made by Guyanonymous
Negative prompt: blurry, lowres
Steps: 20, Sampler: Euler a, CFG scale: 7, Seed: 123
```

To have it on all the time, go to **Settings → Prompt Comment Inserter**, tick **Always on** and fill in your **Default comment text**, then click **Apply settings**. It then adds that comment to every image, even when the section on txt2img / img2img is closed.

The console shows one line per generation saying whether the comment was added and to how many files, so you can check it's working. You can turn this off in the same Settings page.

## Where the comment ends up

- Images auto-saved to your outputs folder (PNG, JPEG and WebP)
- Images saved with the **Save** button
- The generation info shown under the gallery, and **Send to txt2img / img2img**
- Images downloaded straight from the gallery
- Grid images (can be turned off in Settings)

## What it does not do

- It never changes what is generated. The comment is only added to the saved metadata, after sampling, hires fix and other extensions (ADetailer and so on) have finished.
- It doesn't add the comment to the file name, or to images from the Extras tab.
- If the comment is already in the prompt, it isn't added a second time.

## Tag existing images

To add comments to images you've already made, use the companion web app, [Prompt Comment Tagger](https://github.com/Guyanonymous-x/Guyanonymous_MetaData_Prompt_Comment_Inserter).

## License

Free for non-commercial use, under the [PolyForm Noncommercial License 1.0.0](LICENSE.md). The images you generate with it, and the comments it adds, are yours, including for commercial use. For any other commercial use of the software, open an issue titled "Commercial license request" to ask for permission.
