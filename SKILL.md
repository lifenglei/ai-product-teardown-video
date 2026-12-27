# AI Product Teardown Video

## Recognize the job

- Use this skill when the user sends teardown copy, page images, or both for the daily series about dismantling one AI product.

- Treat the confirmed format as settled and start building without asking the user to restate style, voice, cover, or packaging choices.

- Ask only when a missing product name, one line summary, or usable image would change the result.

## Write the narration

- Split the story into 7 segments in this order: hook, product overview, pain point, core features, competitor comparison, summary, call to action.

- Keep the whole narration near 470 Chinese characters so the finished video lands near 75 seconds at the fixed voice speed.

- Write numbers as Chinese words in the narration, such as a 4.7 rating spoken as the Chinese words for four point seven.

- Keep sensitive figures such as competitor revenue out of the narration and subtitles, and use a safe phrasing such as some ran fast and some never took off.

- Do not speak competitor or partner brand names; replace them with functional descriptions, and note this in the delivery message.

- Add nothing the copy and images do not support, and keep the spoken tone plain and direct.

## Make the voice track

- Synthesize each segment separately with `/opt/hatch/bin/tts` in Chinese at speed 140, using the fixed voice from the IF Drama episode of 2026-12-15, which the user confirmed and asked to keep using.

- Voice: `avocado_v2:vdc_31875`, language `zh`, speed 140. A sample generated with exactly these settings is stored base64-encoded in `assets/voice-sample.mp3.b64.txt` (the push channel is text only); decode it with `base64 -d assets/voice-sample.mp3.b64.txt > assets/voice-sample.mp3`. Reproduce with: `/opt/hatch/bin/tts --text "<segment text>" --voice avocado_v2:vdc_31875 --language zh --speed 140 --output <absolute path>.mp3`.

- If this voice is unavailable in another environment, match the sample: a clear, energetic young male Chinese narration voice, plain spoken delivery, no announcer tone. Keep the same voice across every episode and every segment.

- Measure every segment with ffprobe and check the total before rendering.

- Trim or extend the narration text when the total is far from 75 seconds, and keep the voice and speed unchanged. TTS pace varies between runs, so always trust the measured total.

- The TTS tool does not overwrite an existing output file and silently produces nothing for relative output paths: always use absolute output paths, delete the old file before regenerating a segment, and verify the new duration actually changed.

## Build the picture and subtitles

- Render 1920 by 1080 slides with text on the left and an image on the right, on a dark background with the product accent color.

- Pick one of six theme colors by product type and set it as the theme field in the config: rose for entertainment and social, blue for tools and productivity, green for finance and health, orange for commerce and consumer products, violet for AI creation and games, gold for education and kids products.

- Prefer the product own brand color when it clearly matches one theme, and avoid repeating the previous episode theme when the category is ambiguous.

- Crop the right side image from the bottom screenshot or icon area of the matching user page image, and never search for replacement images.

- Upscale the crop to fit a 560 by 780 box, round its corners, and disclose that a small source crop looks soft when that is visible.

- Put the section label, a two line title, two short support lines, and one accent chip on the left, with a centered segmented page indicator at the bottom: one segment per page, filled in the accent color up to the current page, the page count centered above it, all clear of the subtitles and the player timeline.

- Animate each segment gently so the static slides do not tire the viewer: the right side material fades in over about half a second while sliding in slightly from the right, and the whole frame fades in briefly at each segment start.

- Keep the animation subtle and identical across segments, with no flashing, bouncing, or decorative effects.

- Burn subtitles into the video in white with keywords in yellow, split into short chunks timed by character weight inside each segment.

- Keep subtitle lines short enough to read at 60 point size, and keep them clear of the progress bar.

- Run `~/workspace/custom-skills/ai_product_teardown_video/scripts/build_video.py` with a config JSON that lists each segment image, crop box, texts, audio file, and subtitle chunks, and pass the render flag for the final file.

- Extract one frame per segment after rendering, look at the contact sheet, and fix small images, overlaps, wrong text, swapped segment images, or font glyph defects before delivery.

- Report the measured duration, resolution, and file size from ffprobe, and never claim a duration you did not measure.

## Make the cover

- Use the fixed white cover template at 1920 by 1080 for every episode.

- Put the series name at the top left, the product name and one line summary on the left, the product icon large on the right, and the author pill plus tagline at the bottom left.

- Change only the product name, the one line summary, and the icon between episodes.

- Keep every important element inside the center 4:3 safe zone from x 240 to x 1680, because the Bilibili homepage cover center crops the 16:9 image to 4:3.

- Crop the finished cover to the center 4:3 area and view that preview before delivery, so both ratios show the full text and icon.

- Run `~/workspace/custom-skills/ai_product_teardown_video/scripts/make_cover.py` with the product name, summary, icon image, and output path, and view the result before delivery.


## Make the Bilibili and YouTube cover

- Every episode also gets one viral thumbnail image used for both platforms: Bilibili at 1600 by 900 and YouTube as the same image at 1280 by 720.

- Generate a dark cinematic background scene around the episode theme and category, such as a concert stage for a music app, a car interior at night for a car tool, a film strip neon city for AI video, or a desk workflow for a productivity tool.

- Put a two line giant hook on the left, line one white and line two bright yellow, both extra bold with a thick black outline and glow. Distill the hook from the copy; do not repeat the video title.

- Add a small product name label pill at the top left, the user white jacket persona cutout on the right with a bright yellow outline pointing at the product, and a glowing phone result screenshot from the user material in the center left.

- Keep the complete label, hook text, and face inside the center 4:3 safe zone from x 200 to x 1400, and verify with an actual center crop preview before delivery.

- Image models often ignore the safe zone inset and can misspell the product label. Check the crop and spelling, edit to fix, and if text still bleeds past the safe zone, deterministically shrink the whole image to about 80 percent and paste it centered on a blurred, darkened, enlarged copy of itself, then crop check again.

- Persona photos are private cover assets: use them only for covers the user asks for, never package or share the originals, and default to the white jacket persona. This persona is for the teardown lineup; on story or emotion led covers outside the series, leave the user out unless he asks to appear.

## Package and deliver

- Name the package folder with the letter B plus the month and day, such as B1215 for December 15. A second episode on the same day takes a product suffix, such as B1219-Muse, and never overwrites the first.

- Put five things in the folder: the video, the white 16:9 cover, the YouTube cover, the Bilibili cover, and the publishing copy. Name them with the package prefix, for example B1227-CarDash拆解-73s.mp4 with the measured seconds, B1227-封面16x9.png, B1227-YouTube封面.png, B1227-B站封面.png, and B1227-发布文案.md.

- Leave the original page images out of the package.

- Zip the folder and attach the zip in chat, since the cloud workspace cannot write to the user Mac desktop folder for Xiaohongshu material.

- Verify the zip contents with a listing before delivery. Tell the user to unzip and drag the folder into that desktop folder, and name the recommended title when the copy provides one.

- Add one row per delivered episode to the teardown ledger automatically, and update the dragged and published columns only when the user reports them; never assume either state.

- Offer a segment level redo by segment number when the user wants a wording or voice change, and rebuild only that segment before rejoining.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.
