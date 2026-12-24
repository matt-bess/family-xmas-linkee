# Working on the 3D edition

For any Claude window picking this up. More than one may be working on it at the same time, so please keep to the way of working below.

## Rules that always apply

- Only change things under `3d/` and `tools/3d/`. The page at the root (`index.html`), `voices/`, `pics/` and the live game's data are the family's back-up and stay as they are.
- This repo and its site are **public**. No family names, faces, photos, looks, voice recordings, quiz cards or family code, in files or in page addresses. "Marley" (the dog) is fine. Demos and tests use made-up people.
- Never open the real game (`/3d/` or the root page) in a browser: a signed-in one becomes the question master and acts on the live game. For looking at the published copy, use `3d/demo.html` and `3d/games-demo.html`.
- The people are our own cartoon style, not Nintendo's. No other game's name, logo, artwork or music. New tunes must be ours or long out of copyright.
- Keep the credits on the games' front page and in the README (Salamander Grand Piano by Alexander Holm, CC BY 3.0; FluidR3 by Frank Wen, MIT).
- UK English, short and friendly wording. Players are 17 to 70 and may be reading it from a sofa.

## Setting up (a fresh machine)

    git clone https://github.com/matt-bess/family-xmas-linkee /home/claude/family-xmas-linkee
    mkdir -p /home/claude/build && cd /home/claude/build && npm init -y >/dev/null && npm i playwright-core@1.66.1
    pip install --break-system-packages segno

The tests look for Chrome's headless shell under `/opt/pw-browsers` (the folder is written at the top of `tests/rig.mjs` and in `tests/g.mjs`; change the number there if yours is different). There's no graphics chip, so 3D is drawn slowly by the processor: run one test at a time.

To publish, the session needs push access to the repo (`matt-bess/family-xmas-linkee`, branch `main`).

## Changing something

1. Edit the sources in `tools/3d/src` (Linkee) or `tools/3d/src/games` (the side games). Never edit the pages in `3d/` that are made from them: `index.html`, `show.js`, `gift.js`, `games.html`, `games/*`.
2. Build: `tools/3d/build.sh 20261224-99 20261224-99` (Linkee, then the side games; use `-` to skip one). Any number will do for testing.
3. Test. From `tools/3d/tests`: `node w88.mjs` (one of the numbered checks), `node full.mjs full` (the whole quiz played by five pretend phones, about 15 minutes), `./g.sh gs-singles.js` (the side games with pretend phones). Pictures land in `tests/out/`: look at them. The tests serve `3d/` from this copy of the repo, with a stand-in database, and never touch the real one.
4. Publish: `tools/3d/publish.sh "What's new, in a line"`. It saves your work, brings in what other windows have done, works out the build numbers, rebuilds, checks for private things and pushes. The site follows two to five minutes later. If it says two windows changed the same lines, put that right by hand and run it again.

After publishing, Matt refreshes the question master screen on his phone and the TV and other phones follow. If he's in the middle of playing, wait until he's finished or ask him first.

The shell can't reach github.io. To check what's live, fetch a file from the site with a web tool, such as `https://matt-bess.github.io/family-xmas-linkee/3d/games/tv.js?check=1` (add a new number each time).

## Adding a side game

The side games live on one page, `3d/games.html`: a TV half (`tv.js`) and a phone half (`pad.js`), which talk through `net.js`. Pickleball, Bauble Smash and Carols came first and are built in. Newer games plug in, so two windows can each add one without touching the same lines.

1. Add the game to `src/games/extra.json`:

   | Key | What it is |
   |---|---|
   | `id` | short name, lower case. Your files are `<id>-tv.js`, `<id>-pad.js` and, if `css` is true, `<id>.css` |
   | `on` | `false` until it's finished. `TRY=<id> tools/3d/build.sh …` puts it in for testing |
   | `n`, `s` | its name, and a few words about it |
   | `pic` | its picture: `3d/ui/g-<pic>.webp`, about 200 pixels high, clear background |
   | `ask` | what the TV says while it draws the players, such as "Who's on court?" |
   | `max` | the most people who can play at once |
   | `min` | 1 if somebody can play alone |
   | `kinds` | the ways to play. `k` id, `n` name, `sides`, `per` (people on each side; 0 means everybody, shared out) |

   That puts it in Linkee's "What are we playing?" chooser, the draw for sides, the side games row on phones and the games' own front page.

2. Copy `blank-tv.js` and `blank-pad.js`. They're a complete, tiny game with every hook explained. In short:

   - **TV:** `game(H, def)` gives back an object with `open(o)` (build the scene on a fresh canvas), `lobby()`, `refresh()`, `sides(list)`, `start()`, `got(peer, m)`, `stop()`, `close()`, and if you need them `state()`, `set(m)`, `left()`, `back()`, `quit(peer)` (say `true` if the others can carry on without them), `stand()`, `cheer()`, `woof()`. While playing, `S.screen` is the game's id; when it's over it's the id plus `over`. `H` has the sounds, messages, XP, players and helpers.
   - **Phone:** `pad(P, def)` gives back `lobby(s)`, `play(s)`, `msg(m)`, `over(s)`, and if you need them `state(s)`, `click(a, v)`, `quit()`, `leave()`. Send with `P.send({k: "…"})`; the TV answers with `net.send(peer, {k: "x", …})`. The keys `st`, `go`, `hit`, `x` and anything starting with `c` are taken for messages from the TV; `set`, `start`, `home`, `quit`, `cheer`, `dog`, `sw`, `p` and `w` for messages from phones. A setting of your own is `data-a="set" data-f="x…"`, which arrives at `set({f, v})`.

3. Drawing. `stage.js` is the engine: soft shadows, glow, film-like colour, and a picture that steps itself down only if the laptop can't keep up. With `free: {…}` you get a camera that can go anywhere (`A.shot(eye, look, {k, fov, cut})`). `court.js` and `piano.js` show the other way, a rendered picture behind real 3D. `../people.js` has the family's characters and `../dog.js` has Marley: `X.people` and `X.dog` in `open()`, and `court.js` shows how to stand, move and animate them.

4. Phones usually have a direct line to the TV over the Wi-Fi (`peer.fast`), quick enough to stream a finger moving. When a network won't allow it, messages go through the database and take a quarter of a second or more, so a game must still work if only the finished shot arrives. Don't send more than a few messages a second on the slow road.

5. Sounds: `H.snd.play("pock", {v, r, at})` plays one that's loaded already (the lists are in `main.js`, `snds()`). For your own, or others from `3d/sfx` and `3d/gsfx`, say `H.snd.more({slide: ["mygameset/slide.mp3", .8]})` once: the file, then how loud. `H.say("name")` speaks a word from `3d/gsfx/ump/`; put a new `name.mp3` in there and the build finds it.

6. Points: `H.xpOf(p.pk)` and `H.xpSave({[p.pk]: {n, xp}})`. Best scores can go in a database document of your own called `voices/pk_<something>`.

7. Test it with `w91.mjs` (`GAME=<id> node w91.mjs`) and with a test of your own. The physics and scoring are best in a file with no pictures in it, so they can be tried thousands of times in Node (`psim.mjs` does that for pickleball).

8. When it's finished: set `on` to `true`, add a line to the README, and publish.
