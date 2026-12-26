# NOTES.md — Cat Secretly Running a Christmas Bakery

## Round 1 — Composition plan, palette, layer list

### Composition (1024x1024, painter's order back to front)
- Big central cat (about 700px tall) standing on a wooden counter in the
  lower third, facing slightly left-toward-camera, caught-in-the-act eyes
  (wide, small pupils, slightly open mouth).
- Cat wears a tiny white baker's toque + a red/green striped apron.
- Left paw rests on a wooden rolling pin lying on the counter; right paw
  raises a tray of gingerbread men (readable as a flat silhouette).
- Behind the cat: a glowing oven (warm amber) with a window showing bread
  loaves inside, oven light spilling onto the cat.
- Counter top dusted with flour + a few paw-print streaks (small ovals).
- Above/sides: string lights (colored bulbs along a sagging wire), a small
  green wreath on the oven, jars of candy (red/white stripes) on a shelf.
- A "closed" sign: plain hanging sign shape (no lettering) on the window;
  dark blue window with snow falling outside to sell the secret.
- Lighting: warm amber key light from oven/candle, deep teal night ambient.

### Palette
- bg deep teal:      (16, 36, 52)
- window night:      (24, 48, 66), snow (230,238,246)
- oven body:         (52, 46, 44), oven glow (255,176,74) -> (255,120,40)
- bread/crust:       (198,124,58), highlight (236,170,96)
- wood counter:      (128,84,50) / top (160,108,64)
- cat fur (orange tabby): base (235,156,86), dark stripe (168,96,44),
  cream muzzle/belly (250,224,190), ears inner (232,150,140)
- whiskers/eyes:     near-black (34,30,34), eye (120,180,80) with (240,250,230)
- apron:             red (196,54,48), green (70,132,76), white trim
- hat:               white (245,244,240)
- rolling pin:       (176,124,74)
- gingerbread:       (168,104,52), icing (250,250,245)
- candy jars:        glass (200,220,235), candy red/white
- string lights:     (255,196,60) + red/green/blue bulbs
- wreath:            greens (46,110,60)/(30,84,48), berries red
- flour:             (245,240,228), paw print (150,110,70)

### Layer list (back -> front)
1. background deep teal
2. window (dark) + snow dots + window frame
3. far wall / shelf + candy jars
4. oven (body, door frame, glass, glow, bread loaves) + wreath
5. wall string lights (wire + bulbs) + garland accents
6. counter (front panel + top + flour dusting + paw prints)
7. cat tail (behind body)
8. cat body / legs (tabby with stripes)
9. apron over body
10. cat head, ears (inner), muzzle, stripes, eyes, nose, mouth, whiskers
11. toque (baker hat)
12. rolling pin under left paw + left paw
13. gingerbread tray + right paw
14. "closed" hanging sign (shape only)
15. soft warm light overlay (subtle radial tint) — optional final pass

## Round 2 — Critique against the brief + fixes

### Bugs found
1. **Oven glow hidden**: the door "frame" `round_rect(ov_x0+30, ... , OVEN_D)` is a
   *filled* rounded rect drawn after the glass/bread, so it paints the whole
   oven door dark. Self-check at (790,380) returned dark (50,41,35) not warm.
   -> Fix: draw door panel first, then glass + bread + glow on top.
2. **Bad self-check sample**: `cat cream(470,420)` lands on the mouth line
   (dark). Cream is verified at (460,420)=(250,220,183). -> Re-point to (460,430)
   and add an oven-glow sample at (680,330) + bread at (790,470).

### Against the brief
- Cat reads? Yes — large central tabby (head+body ~700px), ears/whiskers/stripes/
  tail, wide caught-in-the-act eyes with tiny pupils. Good.
- Secret reads? Yes — night window + snow, "closed" hanging sign (shapes only),
  toque+apron uniform, oven glowing behind. Good.
- Warmth? Amber oven glow + string lights + warm overlay. Good once glow fix lands.
- Clutter: shelf+jars+wreath+lights+flour+pawprints is a lot; keep, but dim the
  shelf/jar colors slightly so the cat stays the hero. Minor.
- Craft: deterministic (random.seed(7)), painter's order correct after fix.

### Concrete fixes for v2
- Reorder oven: panel -> glass -> bread -> glow -> frame outline (not filled).
- Draw door frame as outline (thick lines) instead of filled rect.
- Move `import math` to top (avoid repeated import).
- Fix self-check sample points + add bread/glow samples.

## Round 3 — Final verification (constraint by constraint)

1. 1024x1024: IHDR = (1024, 1024) — PASS.
2. PNG valid: magic b'\x89PNG\r\n\x1a\n', IHDR bit depth 8, color type 2
   (truecolor RGB), zlib IDAT + IEND, CRC via binascii.crc32 — PASS.
3. Size < 1 MiB: 21923 bytes (0.021 MiB) — PASS.
4. Output path: /output/entry.png (dir created; honours MAKEFUN_OUTPUT_DIR) — PASS.
5. Stdlib only: imports zlib, binascii, struct, os, random, math — PASS (no Pillow/numpy).
6. Deterministic: random.seed(7) fixed; no other nondeterminism — PASS.
7. Self-checks present and correct:
   bg(20,20)=(16,36,52), oven glow(680,330)=(255,174,73), bread(790,470)=(239,160,83),
   cat fur(470,300)=(236,155,84), cream muzzle(450,438)=(250,220,183),
   apron(470,520)=(198,58,48), counter(100,680)=(160,108,64) — PASS.
8. Brief scene elements: central tabby cat (ears/whiskers/stripes/tail, wide
   caught eyes), toque + apron, rolling pin under left paw, gingerbread tray in
   right paw, glowing oven with bread, flour + paw prints, string lights,
   wreath, candy jars, closed hanging sign (shapes only, no lettering), snow
   window, amber-vs-teal lighting — PASS.
9. No base64 / no embedded generated data; all drawn via shapes in code — PASS.
