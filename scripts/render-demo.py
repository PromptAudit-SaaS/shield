#!/usr/bin/env python3
"""Renders assets/demo.gif from a real run of the built library.

Developer-only: needs Python 3 with Pillow, Node 22+ and `bun run build` first.
The input is the first `text` block of README.md ("See it work"). The script passes it to
`shield` and `unshield` from dist/index.js and draws what they returned. No masked or restored
line is typed in by hand: when the library output or the README example changes, run it again.

    python3 scripts/render-demo.py
"""
import json, os, re, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(PKG, "dist", "index.js")
if not os.path.exists(LIB):
    sys.exit("dist/index.js is missing. Run `bun run build` first.")
VERSION = json.load(open(os.path.join(PKG, "package.json")))["version"]

FONT_DIRS = ["/usr/share/fonts/truetype/dejavu", "/Library/Fonts", "C:/Windows/Fonts"]
def font(name, size):
    for d in FONT_DIRS:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    sys.exit(f"Font {name} not found; install DejaVu Sans Mono.")

# ---------------------------------------------------------------- real run
with open(os.path.join(PKG, "README.md"), encoding="utf-8") as fh:
    blocks = re.findall(r"```text\n(.*?)\n```", fh.read(), re.S)
if len(blocks) < 2:
    sys.exit("README.md must contain the before and after blocks of \"See it work\".")
NOTES, PRINTED = blocks[0], blocks[1]
REPLY = "Send the offer to [NAME_1] at [EMAIL_1]."
RUN = """
import { shield, unshield } from %s;
const { notes, reply } = JSON.parse(await new Response(process.stdin).text());
const { masked, map } = shield(notes);
console.log(JSON.stringify({ masked, map: [...map], restored: unshield(reply, map) }));
""" % json.dumps("file://" + LIB.replace(os.sep, "/"))
r = subprocess.run(["node", "--input-type=module", "-e", RUN], input=json.dumps({"notes": NOTES, "reply": REPLY}),
                   capture_output=True, text=True, encoding="utf-8", timeout=30)
if r.returncode != 0:
    sys.exit(f"Library run failed:\n{r.stderr}")
out = json.loads(r.stdout)
MASKED, RESTORED = out["masked"], out["restored"]
ORIGINALS = sorted((v for _, v in out["map"]), key=len, reverse=True)
if MASKED != PRINTED:
    sys.exit("The library output differs from the after block printed in README.md; no file written.")
if "[" in RESTORED or not ORIGINALS:
    sys.exit(f"Unexpected restore result: {RESTORED}")
before, after = NOTES.split("\n"), MASKED.split("\n")
if len(before) != len(after):
    sys.exit("Before and after must have the same number of lines.")

# ---------------------------------------------------------------- drawing
# Large type on a narrow canvas: GitHub scales the picture to the screen width, so on a phone the
# letters are a quarter of their drawn size. Long lines wrap instead of shrinking the type.
W = 1000
BG = (13, 17, 23); BAR = (22, 27, 34); FG = (226, 232, 240); DIM = (132, 145, 165)
RED = (240, 84, 88); AMBER = (236, 184, 76); GREEN = (112, 206, 154); ACC = (120, 170, 255)
f = font("DejaVuSansMono.ttf", 26); fb = font("DejaVuSansMono-Bold.ttf", 26)
fs = font("DejaVuSansMono.ttf", 18); fsb = font("DejaVuSansMono-Bold.ttf", 18)
ft = font("DejaVuSansMono.ttf", 20); ftb = font("DejaVuSansMono-Bold.ttf", 20)
X, LH, LAB, COLS, TOP, FOOT_H = 36, 36, 30, 59, 74, 104
PLACEHOLDER = re.compile(r"\[[A-Z_]+_\d+\]")
ORIGINAL = re.compile("|".join(re.escape(o) for o in ORIGINALS))

def rows(line, pattern, colour, on=True):
    """Wraps a line to COLS and returns rows of (text, colour, bold) runs; matches of `pattern` get `colour`."""
    hit = [False] * len(line)
    for m in pattern.finditer(line) if on else []:
        for k in range(m.start(), m.end()): hit[k] = True
    res, start, indent = [], 0, ""
    while True:
        room = COLS - len(indent)
        end = len(line) if len(line) - start <= room else start + room
        if end < len(line):
            cut = line.rfind(" ", start, end)
            if cut > start: end = cut + 1
        runs, k = [(indent, FG, False)] if indent else [], start
        while k < end:
            j = k
            while j < end and hit[j] == hit[k]: j += 1
            runs.append((line[k:j], colour if hit[k] else FG, hit[k])); k = j
        res.append(runs)
        if end >= len(line): return res
        start, indent = end, "  "

BEFORE_PLAIN = [r for l in before for r in rows(l, ORIGINAL, AMBER, False)]
BEFORE_MARKED = [r for l in before for r in rows(l, ORIGINAL, AMBER)]
AFTER_ROWS = [rows(l, PLACEHOLDER, GREEN) for l in after]  # kept per line: one masked line appears at a time
REPLY_ROWS = rows(REPLY, PLACEHOLDER, GREEN)
RESTORED_ROWS = rows(RESTORED, ORIGINAL, AMBER)
CODE1 = "const { masked, map } = shield(notes);"
CODE2 = "unshield(reply, map);"
STEPS = ["1  Your text", "2  What the model sees", "3  Reply restored"]
FOOT = "Fictional values · real library output · same text as in the README"
CLOSING = "Unrecognised values stay as they are. Review before you send."
Y_CODE1 = TOP + LAB + len(BEFORE_MARKED) * LH + 14
Y_AFTER = Y_CODE1 + LH + 10
Y_REPLY = Y_AFTER + LAB + sum(len(r) for r in AFTER_ROWS) * LH + 14
H = Y_REPLY + LAB + (len(REPLY_ROWS) + 1 + len(RESTORED_ROWS)) * LH + 22 + FOOT_H

def frame(n_before, marked, c1, n_after, reply, c2, restored, cursor, step, closing=False):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 52], fill=BAR)
    for i, c in enumerate([RED, AMBER, GREEN]):
        d.ellipse([22 + i * 26, 18, 38 + i * 26, 34], fill=c)
    title = f"PromptAudit Shield {VERSION} · in your process · no network"
    d.text(((W - d.textlength(title, font=fs)) / 2 + 30, 16), title, font=fs, fill=DIM)
    y = TOP
    def label(txt):
        nonlocal y
        d.text((X, y), txt, font=fs, fill=DIM); y += LAB
    def line(runs):
        nonlocal y
        x = X
        for text, colour, bold in runs:
            d.text((x, y), text, font=fb if bold else f, fill=colour); x += d.textlength(text, font=fb if bold else f)
        y += LH
    def code(txt, cur):
        nonlocal y
        d.text((X, y), ">", font=fb, fill=ACC); d.text((X + 30, y), txt, font=f, fill=ACC)
        if cur:
            w = d.textlength(txt, font=f); d.rectangle([X + 34 + w, y + 3, X + 48 + w, y + 31], fill=FG)
        y += LH
    label("notes: your text, it stays in your program")
    for r in (BEFORE_MARKED if marked else BEFORE_PLAIN)[:n_before]: line(r)
    y = Y_CODE1
    if c1 is not None: code(c1, cursor == 1)
    y = Y_AFTER
    if n_after:
        label("masked: this is all the model receives")
        for group in AFTER_ROWS[:n_after]:
            for r in group: line(r)
    y = Y_REPLY
    if reply:
        label("the model's reply, restored on your side")
        for r in REPLY_ROWS: line(r)
    if c2 is not None: code(c2, cursor == 2)
    if restored:
        for r in RESTORED_ROWS: line(r)
    d.rectangle([0, H - FOOT_H, W, H], fill=BAR)
    x = X
    for i, lab in enumerate(STEPS):
        active = i == step
        d.text((x, H - FOOT_H + 16), lab, font=ftb if active else ft, fill=FG if active else DIM)
        w = d.textlength(lab, font=ftb if active else ft)
        if active: d.rectangle([x, H - FOOT_H + 44, x + w, H - FOOT_H + 47], fill=ACC)
        x += w + 40
    d.text((X, H - 38), CLOSING if closing else FOOT, font=fsb if closing else fs, fill=FG if closing else DIM)
    return im

frames, dur = [], []
def add(im, ms): frames.append(im); dur.append(ms)
def typed(cmd): return [cmd[:i] for i in range(3, len(cmd), 3)] + [cmd]

NB, N = len(BEFORE_MARKED), len(AFTER_ROWS)
full = frame(NB, True, CODE1, N, True, CODE2, True, -1, 2, True)
add(full, 4500)  # first frame is the complete result, so a paused player still shows the example
for n in range(1, NB + 1): add(frame(n, False, None, 0, False, None, False, -1, 0), 260)
add(frame(NB, False, None, 0, False, None, False, -1, 0), 1200)
add(frame(NB, True, None, 0, False, None, False, -1, 0), 2400)
add(frame(NB, True, "", 0, False, None, False, 1, 1), 400)
for t in typed(CODE1): add(frame(NB, True, t, 0, False, None, False, 1, 1), 55)
add(frame(NB, True, CODE1, 0, False, None, False, 1, 1), 400)
for n in range(1, N + 1): add(frame(NB, True, CODE1, n, False, None, False, -1, 1), 550)
add(frame(NB, True, CODE1, N, False, None, False, -1, 1), 2600)
add(frame(NB, True, CODE1, N, True, None, False, -1, 2), 2200)
add(frame(NB, True, CODE1, N, True, "", False, 2, 2), 400)
for t in typed(CODE2): add(frame(NB, True, CODE1, N, True, t, False, 2, 2), 55)
add(frame(NB, True, CODE1, N, True, CODE2, False, 2, 2), 400)
add(frame(NB, True, CODE1, N, True, CODE2, True, -1, 2), 2400)
add(full, 6000)

palette = full.quantize(colors=48, dither=Image.Dither.NONE)
q = [fr.quantize(palette=palette, dither=Image.Dither.NONE) for fr in frames]
target = os.path.join(PKG, "assets", "demo.gif")
q[0].save(target, save_all=True, append_images=q[1:], duration=dur, loop=0, optimize=True)
if "--stills" in sys.argv:
    full.save(os.path.join(tempfile.gettempdir(), "shield-demo-last.png"))
    frames[len(frames) // 3].save(os.path.join(tempfile.gettempdir(), "shield-demo-mid.png"))
print(f"{W}x{H} · {len(frames)} frames · {sum(dur) / 1000:.1f} s · {os.path.getsize(target)} bytes · {target}")
