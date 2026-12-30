# draw

A Claude Code skill that turns your sketch into the real thing. It opens a blank canvas, you draw what you want and press Done, and Claude builds it.

![A sketch of a tip calculator next to the working one Claude built from it](images/example.png)

## Install

Requires Python 3. Chrome, Edge, Chromium or Brave is needed to put the result on the canvas.

```
claude plugin marketplace add madebypaul/draw
claude plugin install draw@draw
```

Start a new session and type `/draw`, or just say "draw".

## Notes

- Say "look" at any time and Claude sees the drawing so far.
- Paste a screenshot and draw on it to show what should change.
- Claude puts the result on the canvas. Mark it up and press Done to change it.
- Save keeps a drawing in your Pictures folder. Open it again to carry on.
- The canvas runs on your computer. Drawing uses no tokens until you press Done or ask Claude to look.
