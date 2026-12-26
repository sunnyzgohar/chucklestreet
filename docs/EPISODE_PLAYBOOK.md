# Chuckle Street - episode playbook (handoff, 2026-12-22)

How a new **Mr. Bowly** episode gets made and published - written so any session can pick the work up. Everything
heavy runs on GitHub Actions in this repo, never on the owner's PC (no local renders, no GPU). This file is the brain
that used to live in a single session. Times for the owner: **Pakistan time (PKT = UTC+5), with am/pm**.

## The owner's standing rules (do not break)
- **Daily publishing** (owner, 22 Dec): one episode a day at **9:00 pm PKT = 16:00 UTC**. Uploads go up PRIVATE with
  `publish_at` (YouTube schedules them) so the owner can review in Studio. Automation is approved: push to `main`,
  dispatch workflows and publish without asking (owner, 22 Dec: "need automation so no asking").
- **Episodes 5-10 minutes** (aim 5:05-5:30). The goal must be obvious in the first 20 s.
- Acting: closed eyes drawn (lids), nobody floats (feet on something), laughs read as laughs (`A.pidge_laugh`),
  don't over-zoom (`--camera` avg zoom ~1.2-1.3), faces inside heads.
- **Reaching up (learned in E7):** Bowly's `arms="up"` hands are at ear level and his tea cosy pokes ~100 px higher.
  Stage every reach for something overhead with him ~85 px to the SIDE of it (front hand under it), or his head
  hides it and the "so close" reads as "already there".
- **Full detailing:** doors really open/shut (`A.go_in`/`A.come_out`), every prop has an origin we saw, nobody
  teleports, whatever is left somewhere stays there (draw it in the scene from `marks`).
- **SEO ground rule (every video, every channel):** research what people search (YouTube autocomplete:
  `https://suggestqueries.google.com/complete/search?client=firefox&ds=yt&hl=en&q=<topic>`), title = searched topic as
  a hook FIRST, then `| Funny Cartoon |`, `Mr. Bowly Ep N` LAST; description = keyword intro (~150 chars) + story +
  chapters (0:00 first, 3+, 10 s+ apart) + series blurb + links + 3 hashtags; tags topic-first (<500 chars). See
  `publish/season1.py` header. Renaming an uploaded video: keep the old title in `old_titles`.
- **Every series thumbnail shows "EPISODE n"** (owner, 23 Dec): `design/thumbnails.py` `badge()` puts it bottom-left
  on every candidate automatically (YouTube's length stamp is bottom-right). To re-badge thumbnails already chosen:
  `thumbnails.yml mode=badge episodes=1,2`, commit the results to `publish/thumbnails/`, then
  `publish.yml set_thumbnails=1,2` re-uploads them.
- General audience, **not Made for Kids**: never "for kids" wording. Silent comedy: no dialogue, no text gags that
  need English (short signs are fine).
- Never print/commit secrets. Never touch other repositories. Original work only (no copied characters).

## The machine (all in this repo)
- `engine/` - toon (Pen drawing, camera), rigs (Bowly: `hat` on/none/cosy, socks, arms incl. climb/push/carry/
  balance/tip/reach/up/hold/sip/dive...; Pidge: `hat`, `carry`, `laugh`, `peck`, `fly`; Biscuit: `carry`, `run`,
  `wag`, `sniff`), director (Episode/Actor timelines, shots `follow`/`hold`/`on`/`move`, `--beats`, `--camera`,
  `--stills t1,t2 --sheet`), actions (go_in/come_out/from_pocket/pick_up/slip_fall/pidge_fly...), sets (home, high
  street, park, living room; `paint_park(near_trees=)`, `paint_living_room(table=, cushions=)`).
- `episodes/s01eNN_*.py` - one script per episode. **Copy the newest one as the template** (E7
  `s01e07_the_lightbulb.py`, E6 `s01e06_hat_thief.py`): helpers (`F`, `later`, `fly`, `spray`, `bowly_point`,
  `head`, `hand`, camera helpers), `marks` for everything the scene draws, a `Scene` class (`set_time`,
  `draw_dynamic`, `draw_front`, `overlay`), `beats`, score sections. Pidge's chick (born in E6) is drawn by the scene
  (`draw_chick`), not an actor. Bowly wears the TEA COSY since E6 (`hat="cosy"`) - his bowler is Pidge's nest.
- Workflows (dispatch with `gh workflow run <file> -R sunnyzgohar/chucklestreet --ref main -f ...`):
  - `stills.yml` (`script=episodes/X.py`, `args="--beats"` / `"--camera"` / `"--stills 9.5,40,... --sheet"`):
    beats + length in the log; stills + 3x3 contact sheets as artifact `stills`. **Always** check `--beats` (length),
    `--camera`, then 40-80 stills with `--sheet` and LOOK at every sheet before rendering.
  - `render.yml` (`episode=sNNeNN_x.py`): ~8-10 min; artifact `<script>-video` (90 days); log shows LUFS (-14).
  - `thumbnails.yml` (`mode=make`, `episodes=N`): candidates A/B/C from `design/thumbnails.py` PICKS[N]
    (t, cam (zoom, dx, dy) around Bowly's feet or None, text, pos). Pick the clearest funny face + big text; copy the
    chosen JPG to `publish/thumbnails/S01E0N.jpg`.
  - `shorts.yml` (`only=id,id`): cuts `publish/shorts_plan.py` entries; the square follows Bowly automatically;
    review the `<id>_strip.png` files (8 frames) for framing. Batches are additive (publisher reads the last 8).
  - `publish.yml` (`max_uploads=1`, `max_shorts=0`, `dry_run`): uploads missing episodes (title match, incl.
    `old_titles`), thumbnails, playlist, 10 languages, description links, reschedules moved slots, makes due ones
    public (safety net). Crons run it 3x daily + checks at 9:10/9:40 pm PKT; one Short a day at 7 pm PKT.
- `publish/season1.py` - one dict per episode: `file`, `artifact=(render run id, "<script>-video")`, `thumbnail`,
  `publish_at` (next free daily 16:00 UTC slot), SEO `title`, `intro`, `story`, `chapters` (from the beats),
  `tags`. **Add an episode here only after its render run exists** (else publish runs fail to download it).
- `publish/translations.py` - `EPISODES[N]` = 10 languages (es pt hi id ar fr de ru tr vi): (title, story);
  title pattern `<hook> | Mr. Bowly Ep N | <"funny cartoon" in that language>` (tr "Bölüm N", vi "Tập N").
- `publish/shorts_plan.py` - 6-7 Shorts per episode (11-31 s, one gag each, hook text, title with
  `#shorts #funnycartoon`, unique titles); newest episode's block goes right after the E6 block.

## Making one episode (the routine)
1. Premise: the outline idea; goal obvious by 20 s; 12-20 escalating tries (rule of three), callbacks to earlier
   episodes, a topper; Pidge (+ chick) reacts and laughs; Biscuit when outdoors. Plan ~45 beats for ~5:10.
2. Write the script from the template. Length is always short on the first draft (E6 3.5 -> 5.1, E7 3.0 -> 4.6):
   add real gags, not padding.
3. `--beats` + `--camera`; fix timeline errors; reach 5:05+.
4. `--stills ... --sheet`: check framing (heads inside the frame top!), floating, props, continuity. Fix, repeat.
5. Render; check LUFS ~ -14 in the log.
6. Thumbnails (3 candidates) -> pick -> `publish/thumbnails/S01E0N.jpg`.
7. SEO metadata in `season1.py` (+ chapters from the beat list, each 10 s+ apart, first 0:00) and the 10
   translations; titles unique; tags < 500 chars.
8. Shorts: 6-7 entries in `shorts_plan.py`, run `shorts.yml` with those ids, check strips.
9. Commit + push to `main` (end commit messages with the Co-Authored-By line used in this repo), dispatch
   `publish.yml` (`max_uploads=1`), check the log: "uploaded ... YouTube publishes it <date> 09:00 PM PKT".

## Gotchas (learned the hard way, E8-E9)
- **A doorway hides everything near it.** While anyone is IN a `Door` (`go_in`/`come_out`/an `inside` window),
  `Door.draw_front` pastes the plate over x0-170 .. x1+170: props, other characters and scene details there vanish.
  Keep big props 170 px+ clear during those windows (give a piece a last shove and let it slide into the doorway on
  its own, the pusher staying back), and draw things lying on the ground in `draw_front` after the door.
- **Characters are drawn in every location.** When the camera cuts outdoors while Bowly is indoors (or back), set him
  `visible=0`/`1` at the cut; E9's sofas carry a `loc` field so props only draw where they are.
- **lean:** positive = forward (into a push, nose to a window); negative = backward (pulling, knocked back).
- **Biscuit under the fence:** draw him clipped at the first picket (E9 `draw_biscuit_clipped`), or his head (and
  whatever he carries) shows past the fence while his body "goes under".
- **Push staging:** hands reach ~112 px ahead of his feet (`GAP`): stand at the end of the thing + 112; a walking
  push is `pose(..., legs="walk", phase=+...)` (phase grows when walking forwards).
- `paint_living_room(table=False, sofa=False)` for an episode that moves them: draw your own (E7/E9 do).

## Queue (as of 2026-12-26, ~6:05 am PKT)
- (A pause on 23-26 Dec moved the daily slots: E8 26 Dec, E9 27 Dec, E10 28 Dec - 9:00 pm PKT each.)
- **E9 "Moving Day"** - 5:04, scheduled Sun 27 Dec 9:00 pm PKT (https://youtu.be/lN7hCysgRFQ), render 51871791302,
  thumbnail A "PIVOT!", 19 chapters, 10 languages, 7 Shorts (Shorts run 51873137934). Title "Sofa Won't Fit Through
  the Door: Moving Day Fail | Funny Cartoon | Mr. Bowly Ep 9" (searched: "sofa won't fit through door", "moving sofa
  fail", "moving couch through door", "funny moving day animation"). The chick FLIES for the first time at the end
  (set-up for E10). Engine: `paint_living_room(sofa=False)`; see Gotchas above.
- **E8 "Painting the Fence"** - 5:02, scheduled Sat 26 Dec 9:00 pm PKT (https://youtu.be/A3J5NF0J4RQ), 7 Shorts.
  Engine bits it added: `paint_home(fence=False)` + `S.FENCE_*`, Pidge `robin=1`, Biscuit `redtail=1`.
- **E6 "Hat Thief"** - public since Tue 22 Dec 9:00 pm PKT (https://youtu.be/wDxbOVE3iKE). Done.
- **E7 "The Lightbulb"** (`episodes/s01e07_the_lightbulb.py`) - 5:14, stills-checked, rendered on 23 Dec; SEO
  title "Changing a Light Bulb Goes Wrong | Funny Cartoon | Mr. Bowly Ep 7" (searched: "changing a light bulb",
  "changing a lightbulb on a tower", "light bulb cartoon", "power outage cartoon"), 10 translations, 7 Shorts;
  publishes **Wed 23 Dec 9 pm PKT**.
- **E10 "Bowly's Birthday" (finale)** - Mon 28 Dec 9 pm PKT. Everything goes wrong at his party; topper: Pidge (and
  the chick, now flying) give him back his BOWLER from the nest - the tea cosy goes to the chick. Season compilation
  later (render all 10 into one long video).
- After E10: ask the owner (one question, with a recommendation) what the daily video should be next (more Bowly from
  `docs/season1_outline.md`, compilations, or the new series).
