# Craft: what makes a post worth finishing

Read before sketching ideas and before building a page. The principles come from studying two code-made films
(`references/sources.md`). Use the reasoning, not their look: no chalk, blackboard, galaxy or torch-lit forest.

## Eight principles

1. **One object carries the story.** Something from the app's world is there in the first frame, keeps moving, changes
   form and is there at the end. Scenes connect because the object becomes the next thing, not because of a cut. In a
   slideshow it runs off the right edge and continues on the next slide, which is the reason to swipe.
   *A receipt for a budget app: it prints, grows longer than the table, folds into a boat, and ends as a small stub.*
2. **Start in the middle of the action.** No intro, logo or fade from black. The pen already touches the paper.
3. **The last frame answers the first.** Open with a question, end by handing the viewer something: a choice, a next
   step, the object itself. If the end leads back into the start, the loop earns a second watch.
4. **Move, then hold.** Change something, then stand still long enough to read. Plan about 0.35 s per word plus half a
   second. During a hold the scene still breathes: drifting light, dust, a small camera sway.
5. **One place to look.** Each frame has one brightest, sharpest or only moving thing. Darkness, blur and empty space
   hide the rest, and that also means less to build.
6. **Few words.** At most about 8 per beat, in spoken language. Text belongs to the scene where it can: printed on the
   receipt, stuck to the fridge, typed in the search field.
7. **Imperfection comes last.** Composition, then light and colour, then grain, sway and compression. Texture on a weak
   composition only hides why it is weak.
8. **Every number has a source.** It is in `claims.md` with its link, or it is not on screen.

## Shape of a 15–30 second film

| Seconds | Job |
|---|---|
| 0–1.5 | The strangest or most recognisable frame, already moving. Readable with the sound off |
| 1.5–6 | The problem, specific enough that the right person feels caught |
| 6–14 | It gets worse, or the usual fix fails |
| 14–22 | The turn. The app enters as part of what the person does, once |
| 22–end | The result, and the last frame that answers the first |

A slideshow follows the same arc in 6 to 9 slides, one beat per slide. Every slide must also make sense as a single
picture.

## The page contract

`scripts/render.mjs` opens one HTML page and calls it frame by frame:

```html
<script type="module">
const PLAN = [            // the only place where times and words live
  { id: 'hook',  move: 1.2, hold: 1.6, text: 'Where did it go?' },
  { id: 'worse', move: 1.0, hold: 1.8, text: 'I only bought coffee' },
];
let at = 0;
for (const b of PLAN) { b.t0 = at; b.t1 = at + b.move; at = b.t1 + b.hold; }

const clamp = x => Math.min(1, Math.max(0, x));
const ease = x => { x = clamp(x); return x * x * (3 - 2 * x); };
const noise = n => { const s = Math.sin(n * 127.1) * 43758.5453; return s - Math.floor(s); };   // seeded, never Math.random

function render(t) {      // draws second t from nothing: no state left over from the frame before
  const b = PLAN.findLast(b => t >= b.t0) ?? PLAN[0];
  const p = ease((t - b.t0) / b.move);              // 0..1 while moving, 1 during the hold
  const sway = Math.sin(t * 0.9) * 4;               // ambient motion runs on t, so holds stay alive
  // …set styles, or draw on a canvas or three.js scene
}
window.FILM = { duration: at, render, slides: PLAN.map(b => ({ id: b.id, t: b.t1 + b.hold / 2 })) };
</script>
```

- Lay the page out from `innerWidth` and `innerHeight`, because it also renders at 1080x1350.
- Put `data-text` on every text element, so its size and margins are checked. When a line has been
  read and is leaving the frame, remove its `data-text`. Canvas text isn't checked: look at it.
- Hide text that belongs to another beat with `visibility` or `opacity: 0`, not by moving it off screen.
- Fonts, images and libraries sit next to the page. The network is blocked so that a render never changes on its own.
- Use the simplest medium the idea needs: HTML and SVG for paper, type and interface; canvas for thousands of particles;
  three.js for real depth and light. If Blender is installed and the idea needs it, render its frames in the same layer
  order and join them with `scripts/make_video.py`.
- After a fix, re-shoot only that part: `scripts/render.mjs video page.html --out film.mp4 --redo 4-6.5`. If the change touches
  other seconds, run it without `--redo`.

## Sound

Time it from the same plan: a sound belongs to a movement. Use sound the user owns or may use commercially, record real
objects, or synthesise it. For a TikTok sound, leave the video quiet and pick the sound in the app. You can't
hear the result, so read the loudness that `scripts/make_video.py` prints and tell the user the mix needs their ears.

## Before showing it

- Is frame one interesting with the sound off and at the size of a thumbnail?
- Can you say what the object is and what happens to it, in one sentence?
- Does any slide look like the same card with new words? Rebuild it around the object.
- Could a competitor post this unchanged? Then it isn't about this app's people yet.
