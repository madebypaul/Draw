---
name: draw
description: Sketch it and Claude builds it
when_to_use: The user says just "draw", or wants to sketch, draw or wireframe something themselves for Claude to see or build. Not for asking Claude to make a picture, chart or diagram.
license: MIT
metadata:
  author: madebypaul
---

The user draws on a canvas. You can look at it, draw on it, build it, and put the result back on it.

What they typed with the command, if anything: $ARGUMENTS

## Open the canvas

Run the script in the background (`run_in_background`). It prints `CANVAS:` with an address and `PICTURE:` with a path, then runs until the user presses Done or closes the page.

- **With the app's built-in browser** (`mcp__Claude_Browser__preview_start`, loaded or deferred): run `python -I "${CLAUDE_SKILL_DIR}/draw.py" --no-browser` and open the address with `preview_start`. If the pane is hidden, show it with `mcp__ccd_view__show_pane` (pane `preview`) when you have that tool.
- **Otherwise:** run `python -I "${CLAUDE_SKILL_DIR}/draw.py"`. It opens the user's own browser. Add the address to your reply in case it did not.

Then say only: "Draw it and press Done. Say "look" any time." End your turn; you are woken when the script ends. Never click or type on the page: it is the user's.

If `python` is not found, use `python3`. If neither is, say the skill needs Python 3 and stop.

## While they draw

The picture is always up to date. Read it only when they say "look", ask about the drawing or press Done, because every look costs tokens. For "look" or a question, answer in a line or two and do not build yet. A white picture is an empty canvas.

To draw on it yourself when they ask, Read the picture, then send shapes to the script's input:

```
python -I "${CLAUDE_SKILL_DIR}/draw.py" --add "<PICTURE path>" <<'EOF'
[{"box": [40, 60, 200, 48]}, {"text": [56, 70, "Search"]}]
EOF
```

Shapes: `{"line": [[x, y], ...]}`, `{"curve": [[x, y], ...]}`, `{"box": [left, top, width, height]}`, `{"circle": [x, y, radius]}`, `{"arrow": [x1, y1, x2, y2]}`, `{"text": [left, top, "words"]}`. Positions are pixels in the picture you just read. Text is about 20 high and 10 wide per letter. Your marks are orange. Do not cover theirs. Read the picture once more to check.

## When the script ends

- `DONE:` in one step, run `python -I "${CLAUDE_SKILL_DIR}/draw.py" --again "<PICTURE path>"` in the background, so the canvas stays live, and Read the picture. Then build it, or change what is different if it is already built.
- `CLOSED:` if it is already built, say nothing about it. If you are building, finish without `--show`. Otherwise Read the picture. White: say nothing was drawn. If not, ask whether to build it.

If they closed it by mistake, open the canvas as before with `--reopen "<PICTURE path>"` added. Their drawing is still there.

## Read the drawing

- Follow the layout, order and proportions, not the wobble: rough lines mean straight, evenly spaced ones.
- Words are real. Use them exactly, fixing only obvious slips.
- Squiggles are placeholder text. A box with an X or a small scene is an image.
- Arrows and notes are instructions, such as "goes to page 2" or "make this blue". Do them, do not draw them.
- Areas filled with a colour want that colour. Line and highlighter colours only tell parts apart.
- A screenshot or photo with marks on it means: change this, where it is marked.
- What the user typed or said wins over the drawing.

## Build it

Do not describe the drawing back. In a project, build with its own framework, components and styles. Otherwise make one self-contained HTML file. Make it look finished, with buttons, inputs and links that work. If it is not a screen, make what it is: a game, a logo, a floor plan. Ask one short question only if you cannot tell at all.

Then put the result on the canvas:

```
python -I "${CLAUDE_SKILL_DIR}/draw.py" --show "<PICTURE path>" <file, address or image>
```

Add `--size 390x844` for a phone screen. Read the picture once, compare it with the sketch and fix what does not match. Then show the result with one short line. The user can draw on it and press Done again: their marks are the next changes. A newer `--show` replaces the last one and the marks they sent with it. Open the result in its own tab, never in the canvas's.

The canvas has its own Save button. Saved drawings are in `Draw` in the user's Pictures folder, and `--show` with one of them opens it again.
