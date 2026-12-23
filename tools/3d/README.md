# Family Xmas Linkee: the 3D edition

`3d/` is a copy of the game with a 3D Christmas Eve room on the TV, new phone and question master screens, and a self-playing demo.
It uses the same Firebase project, family code, cards and game document as the page at the root, which is not changed.
Any screen can move between the two links in the middle of a game.

- Game: https://matt-bess.github.io/family-xmas-linkee/3d/
- Demo (made-up teams and cards, never touches the real game): https://matt-bess.github.io/family-xmas-linkee/3d/demo.html

## How the page is made

`3d/index.html` is generated. `tools/3d/src/build_page.py` takes the live game's `index.html` and applies about 60 exact, checked
replacements, so the engine stays the live game's own code. If the live page changes and a replacement no longer matches, the build
stops and says which one.

    tools/3d/build.sh 20261224-1      # a new build number each time, so open screens refresh themselves

| File in `tools/3d/src` | What it holds |
|---|---|
| `a-core.js`, `b-stage.js`, `c-play.js`, `c2-duel.js` (head to head), `d-show.js` | the TV scene, joined into `3d/show.js` |
| `theme.css`, `theme2.css` | styles for phones, then the question master and the TV's overlays |
| `views.js` | page layouts and the players' faces |
| `logic.js` | phone buzzer, throwing, ice, autocue, keys, and the link between the game and the TV scene |
| `duel.js` | head to head: rules, question master controls and phone screens |
| `sound.js` | plays `3d/sfx/*.mp3` (made by `art/sfx.py`) |
| `qr.json` | the QR code for the `/3d/` address |

Saves write `G.build` as the live page's build number (`ENGINE`) and `G.b3` as this edition's. Screens on the old link follow
`G.build`; screens here follow `G.b3`. If the live page gets a new build number, change `ENGINE` in `build_page.py` to match.

## Head to head

Between cards, one player picked at random from each team competes in Stop the clock, Follow the lights or Quick draw. The winner
gets a random letter for their team, but never the one that would finish LINKEE.

- `duel.js` runs the round on the question master's page, in `G.duel`. `G.phase` stays `won` or `dead` the whole time, so screens on
  the old link simply carry on. Each phone times its own player and reports in `teams/<id>.du`, once through Firebase and once as a
  plain web request, in case one of them has stalled.
- `c2-duel.js` is what the TV shows. The page hands it `hhView()` whenever anything changes.
- `G.hh === false` turns the random ones off, `G.hhn` counts how many goes each person has had, and `G.duel.by` is the question
  master screen in charge. If that screen goes quiet, another one takes over.

## Faces

Players' cut-out photos are never in this repo. They live in Firestore as `voices/a_<id>` with a list in `voices/a_index`, readable
only by signed-in members, and are added on the question master's screen under Faces. A team's `pl` field lists who is on it.

## Pictures

`art/` holds the Blender (bpy) scripts for the room, the phone artwork and the dog. They were run in a workshop folder and have its
paths written in, so expect to edit those first. The room is rendered once in four light layers (fire, tree, moonlight, lamps) that
the TV mixes live.

## Tests

`tests/wall.mjs` opens the TV, phones and question master together against the demo's stand-in database and drives them.
`rig-wall.html` has to sit beside `index.html` while testing. Don't publish it.
`w20.mjs` also needs `old-test.html` there: the live page's `index.html` with its three Firebase script tags swapped for `demo-db.js`.
It checks that old and new screens can share one game.
Head to head: `w23` plays all three games on three phones, `w28` and `w29` try the awkward cases, reloads and stalled connections,
`w26` steps the TV scene by hand, `w31` checks small and sideways phones, `w32` lets the demo play itself and `w33` watches memory.
`w35` tries the automatic picture quality on made-up machines, including a laptop that is saving its battery.
