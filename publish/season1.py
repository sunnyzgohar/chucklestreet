"""Mr. Bowly, Season 1 on YouTube: what goes up, with which words, and when.

Read by youtube_publish.py (GitHub only). Episode 1 goes public about 20 minutes after its upload; the others are
scheduled one a day at 9:00 pm PKT (16:00 UTC = 11:00 am New York, 4:00 pm London) - owner, 22 Dec: daily,
not weekly (the channel is new: nobody is waiting for a Saturday). Videos come from the
"Render episode" runs' artifacts (kept 14 days; 90 from E6 on), thumbnails from publish/thumbnails/ (picked 2026-12-21 from the
"Thumbnails" run's candidates).

SEO (owner, 22 Dec - a GROUND RULE for every channel: titles and descriptions must be as searchable as possible).
Keywords come from YouTube's own search suggestions (what people really type), checked 22 Dec: "funny cartoon",
"funny cartoon video/shorts", "cartoon comedy", "funny animation", "silent cartoon comedy", "cartoons without
dialogue", "slapstick cartoon comedy", "animated short film funny", "comedy animation", + per episode ("slipping on ice
funny", "snow day cartoon", "snowman cartoon", "banana peel prank", "new year's resolution", "pigeon cartoon",
"changing a light bulb"). "Mr. Bowly" itself isn't searched yet, so it goes LAST in every title.
  title   = <the searched topic, as a hook> | Funny Cartoon | Mr. Bowly Ep N   (the hook carries the keyword)
  intro   = the first ~150 characters of the description (what search results show): keywords, honestly
  chapters= timestamps from the episode's beats (YouTube "key moments", in Google too): 0:00 first, 10 s apart+
  old_titles: earlier titles of an uploaded episode - the publisher finds the video by them and renames it.
Never "for kids" wording: the channel is general audience, not Made for Kids.

  python season1.py --artifacts    "run-id artifact-name" lines for the workflow to download
"""
import sys

# Umbrella channel (owner, 21 Dec): several series in different styles, Mr. Bowly is the first.
CHANNEL_DESCRIPTION = (
    "Funny cartoons and silent slapstick comedy from Chuckle Street: a new animated episode every day. Meet Mr. Bowly, "
    "the man who never looks up, and Pidge, the pigeon who is always looking down on him.\n\n"
    "Our cartoons have no dialogue, so anyone, anywhere can laugh along: ice and snow, banana peels, snowmen, a "
    "hat-stealing pigeon and one very stretchy lamp cord. Every house on Chuckle Street has its own cartoon series, "
    "and new neighbours (with new shows) are moving in soon.\n\n"
    "Funny cartoon videos, comedy animation and animated short films: slapstick and silent comedy for everyone. "
    "Subscribe for a new episode every day and a funny cartoon short every evening.")
CHANNEL_KEYWORDS = ('"funny cartoon" "cartoon comedy" "funny animation" "silent cartoon" "slapstick cartoon" '
                    '"cartoons without dialogue" "animated short film" "funny cartoon shorts" "comedy animation" '
                    '"animated series" "cartoon series" "Mr. Bowly" "Chuckle Street" "pigeon cartoon" '
                    '"winter cartoon"')

TRAILER_EP = 1  # plays for people who visit the channel page and haven't subscribed yet
PLAYLIST_TITLE = "Mr. Bowly - Funny Cartoon Series (Season 1)"
PLAYLIST_OLD_TITLES = ["Mr. Bowly - Season 1"]          # (found by these, then renamed)
PLAYLIST_DESCRIPTION = ("Mr. Bowly, the funny cartoon series from Chuckle Street: silent slapstick comedy with no "
                        "dialogue. Slipping on ice, a snow day, a snowman contest, the banana peel prank, a New "
                        "Year's resolution, a pigeon who steals his hat, a light bulb that won't change, a "
                        "Christmas fence that won't stay painted and a sofa that won't fit through the door. "
                        "A new episode every day - watch them all in order.")
SUBSCRIBE_URL = "https://www.youtube.com/@ChuckleStreetz?sub_confirmation=1"

BASE_TAGS = ["funny cartoon", "cartoon comedy", "funny animation", "silent cartoon comedy",
             "cartoons without dialogue", "slapstick cartoon", "animated short film", "funny cartoon video",
             "comedy animation", "cartoon", "animation", "Mr. Bowly", "Chuckle Street"]

FOOTER = ("Mr. Bowly is a funny cartoon series from Chuckle Street: silent slapstick comedy with no dialogue, so "
          "anyone, anywhere can laugh along. With Pidge the pigeon and Biscuit the sausage dog. A new funny cartoon "
          "episode every day, and a cartoon short every evening.")
HASHTAGS = "#funnycartoon #cartoon #animation"

EPISODES = [
    dict(ep=1, file="S01E01_The_Icy_Step.mp4", artifact=(50668844907, "s01e01_icy_step.py-video"),
         thumbnail="thumbnails/S01E01.jpg", publish_at="soon",
         title="Slipping on Ice to Get the Newspaper | Funny Cartoon | Mr. Bowly Ep 1",
         old_titles=["He Just Wants His Newspaper... | Mr. Bowly Ep 1 | Funny Cartoon"],
         intro=("Funny cartoon: Mr. Bowly tries 12 ways to cross his icy garden path for the newspaper. Slipping on "
                "ice, silent slapstick comedy with no dialogue."),
         story=("Mr. Bowly only wants his morning newspaper. It's lying right there by the gate. Between him and "
                "the gate: one perfectly frozen garden path, and a pigeon who thinks this is the best show in "
                "town.\n\n12 attempts. 1 newspaper. Zero dignity."),
         chapters=[(0, "The newspaper, by the gate"), (23, "Just walk (on ice)"), (38, "The penguin shuffle"),
                   (71, "A safety rope"), (96, "The fishing rod"), (120, "Bribing the pigeon"),
                   (142, "Tea-tray sledge"), (163, "Pogo stick"), (180, "Cushion stepping stones"),
                   (199, "A kettle of hot water"), (222, "Spiked boots"), (246, "Snowball avalanche"),
                   (258, "A giant magnet"), (277, "Salt"), (297, "The gust"), (308, "The ending")],
         tags=["slipping on ice", "slipping on ice funny", "icy path", "winter cartoon", "snow cartoon",
               "newspaper"]),
    dict(ep=2, file="S01E02_Snow_Shovel.mp4", artifact=(50669473545, "s01e02_snow_shovel.py-video"),
         thumbnail="thumbnails/S01E02.jpg", publish_at="soon",   # owner 21 Dec: all episodes out now (was 26 Dec)
         title="Snow Day: He Can't Miss the 8:00 Bus | Funny Cartoon | Mr. Bowly Ep 2",
         old_titles=["7:59 and the Bus Won't Wait | Mr. Bowly Ep 2 | Funny Cartoon"],
         intro=("Funny cartoon: on a snow day, a blizzard buries Mr. Bowly's front door and the 8:00 bus won't wait. "
                "Silent slapstick comedy with no dialogue."),
         story=("The 8:00 bus stops just past his gate. But overnight a blizzard buried everything, and his front "
                "door now opens onto a wall of snow. Eight minutes on the clock. Fifteen ways to shovel, sweep, "
                "blow, ski and tunnel his way out, and one pigeon who keeps kicking the snow back in."),
         chapters=[(0, "A blizzard, and the 8:00 bus"), (27, "The snow shovel"), (64, "Pidge steals the shovel"),
                   (75, "The neighbour's snow"), (103, "A hairdryer"), (141, "A broom"),
                   (157, "Runaway snow-blower"), (202, "Vacuum cleaner vs. snow"), (228, "A ladder bridge"),
                   (247, "Umbrella off the roof"), (270, "Tennis-racket snowshoes"), (290, "Skis"),
                   (324, "Tunnelling"), (346, "The 8:00 bus")],
         tags=["snow day", "snow day cartoon", "missed the bus", "blizzard", "snow shovel", "winter cartoon"]),
    dict(ep=3, file="S01E03_The_Snowman.mp4", artifact=(50669213548, "s01e03_the_snowman.py-video"),
         thumbnail="thumbnails/S01E03.jpg", publish_at="soon",   # was 2 Jan
         title="Snowman Contest Goes Wrong | Funny Cartoon | Mr. Bowly Ep 3",
         old_titles=["Bigger Snowman, Bigger Problems | Mr. Bowly Ep 3 | Funny Cartoon"],
         intro=("Funny cartoon: a snowman contest with the neighbour goes very wrong. Building a giant snowman, a "
                "sausage dog and a stolen carrot nose, with no dialogue."),
         story=('The snowman next door has a "1st" rosette. Mr. Bowly wants a BIGGER one. Runaway snowballs, a '
                "plank ramp, a basketball shot for the head, and Biscuit, the neighbour's very long sausage dog, "
                "who would really like that carrot nose. Every time Bowly upgrades, next door's snowman gets "
                "better..."),
         chapters=[(0, "The neighbour's prize snowman"), (20, "Rolling the snowball"), (42, "The perfect base"),
                   (65, "A plank ramp"), (99, "Biscuit the sausage dog"), (125, "A basketball for a head"),
                   (148, "The carrot nose"), (172, "A carrot on a string"), (193, "The chase"),
                   (237, "A chilli nose"), (252, "The snowman arms race"), (294, "The GIANT snowman"),
                   (336, "The truth about next door's snowman")],
         tags=["snowman cartoon", "building a snowman", "giant snowman", "snowman contest", "sausage dog",
               "winter cartoon"]),
    dict(ep=4, file="S01E04_The_Peel.mp4", artifact=(50667537885, "s01e04_the_peel.py-video"),
         thumbnail="thumbnails/S01E04.jpg", publish_at="soon",   # was 9 Jan
         title="The Banana Peel Prank | Funny Cartoon | Mr. Bowly Ep 4",
         old_titles=["Never Trust a Pigeon With a Banana | Mr. Bowly Ep 4 | Funny Cartoon"],
         intro=("Funny cartoon: a pigeon plays the banana peel prank on Mr. Bowly, all the way to the cake sale and "
                "back. Silent slapstick comedy with no dialogue."),
         story=("GRAND CAKE SALE, TODAY ONLY. Mr. Bowly wants that cake. Pidge the pigeon has a banana peel and a "
                "plan: every time Bowly gets past it, the peel is waiting for him again. Down the high street, into "
                "the bakery, and all the way home with a towering cream cake... what could go wrong?"),
         chapters=[(0, "Grand cake sale"), (35, "The banana peel"), (49, "The high street"), (59, "The cellar hatch"),
                   (79, "Kicking the peel"), (105, "The magnifying glass"), (124, "Back in 5 minutes"),
                   (154, "The cake!"), (174, "A crate of bananas"), (195, "The road"), (216, "The trolley ride"),
                   (230, "Home again"), (259, "The front door"), (273, "The doormat")],
         tags=["banana peel", "banana peel prank", "pigeon prank", "slipping on a banana peel", "cake",
               "pigeon cartoon"]),
    dict(ep=5, file="S01E05_New_Year_New_Bowly.mp4", artifact=(50872653780, "s01e05_new_year.py-video"),
         thumbnail="thumbnails/S01E05.jpg", publish_at="2026-12-26T16:00:00Z",   # (went public 22 Dec)
         title="New Year's Resolution Fail: Get Fit! | Funny Cartoon | Mr. Bowly Ep 5",
         old_titles=["His New Year's Resolution Lasted One Day | Mr. Bowly Ep 5 | Funny Cartoon"],
         intro=("Funny cartoon: Mr. Bowly's New Year's resolution is GET FIT. It lasts one day: workout fails, a jog, "
                "the park and an exercise bike. No dialogue."),
         story=("New Year's morning. Mr. Bowly stretches on his doorstep, and a coat button pings off his belly. "
                "Right. That's it: GET FIT! Toe touches, jumping jacks, a jog down the high street (past half-price "
                "chocolates and a bakery that smells far too good), pull-ups and a skipping rope in the snowy park, "
                "and a brand-new exercise bike. And one pigeon watching every second of it.\n\n"
                "New year. New Bowly. Same old Bowly."),
         chapters=[(0, "New Year's morning"), (21, "The resolution: GET FIT!"), (55, "Jumping jacks"),
                   (66, "The morning jog"), (90, "The bakery's smell"), (105, "Chuckle Park"), (117, "Sit-ups"),
                   (131, "The pull-up bar"), (146, "Skipping rope"), (162, "Biscuit steals the rope"),
                   (192, "The bus home"), (217, "The TV workout"), (244, "The exercise bike"),
                   (266, "Chocolates"), (289, "The last button")],
         tags=["new year's resolution", "new years resolution", "new year cartoon", "resolution fail", "get fit",
               "workout fail", "exercise bike"]),
    dict(ep=6, file="S01E06_Hat_Thief.mp4", artifact=(50938290657, "s01e06_hat_thief.py-video"),
         thumbnail="thumbnails/S01E06.jpg", publish_at="2026-12-22T16:00:00Z",   # Tue 22 Dec 9:00 pm PKT (was Sat 2 Jan: daily now)
         title="Pigeon Steals His Hat | Funny Pigeon Cartoon | Mr. Bowly Ep 6",
         old_titles=["A Pigeon Stole His Hat | Mr. Bowly Ep 6 | Funny Cartoon"],
         intro=("Funny cartoon: a pigeon steals Mr. Bowly's bowler hat, and he tries everything to get it back. A funny "
                "pigeon cartoon with no dialogue."),
         story=("Mr. Bowly's best bowler hat: breathed on, polished, held up to the light... and snatched right off "
                "his head by a pigeon. A superhero jump, a broom, a trail of bread crumbs, a fishing rod (he gets it "
                "back - for two seconds), a ladder, a chase to the park, snowballs, a pair of shoes, a sausage dog "
                "and an icy tree later, he finally reaches his hat. And finds out why Pidge wanted it so much.\n\n"
                "Some things matter more than a hat. (Not many.)"),
         chapters=[(0, "His best bowler hat"), (18, "A pigeon steals it"), (28, "Jumping for it"),
                   (40, "Creeping up"), (53, "The broom"), (63, "A trail of bread crumbs"), (96, "The fishing rod"),
                   (114, "The ladder"), (144, "The big tree in the park"), (157, "Shake the tree, throw a snowball"),
                   (175, "Throwing his shoes"), (185, "Biscuit steals a shoe"), (211, "The icy trunk"),
                   (222, "Standing on Biscuit"), (232, "The pull-up"), (247, "What's in his hat?"),
                   (257, "The bough snaps"), (267, "The egg hatches"), (277, "A new hat")],
         tags=["pigeon cartoon", "funny pigeon", "pigeon steals", "pigeon steals hat", "bowler hat", "bird nest",
               "funny pigeon cartoon"]),
    dict(ep=7, file="S01E07_The_Lightbulb.mp4", artifact=(51220467477, "s01e07_the_lightbulb.py-video"),
         thumbnail="thumbnails/S01E07.jpg", publish_at="2026-12-23T16:00:00Z",   # Wed 23 Dec 9:00 pm PKT
         title="Changing a Light Bulb Goes Wrong | Funny Cartoon | Mr. Bowly Ep 7",
         intro=("Funny cartoon: changing a light bulb goes wrong. The bulb goes PING, the lamp is out of reach, and "
                "Mr. Bowly tries everything. No dialogue."),
         story=("Tea, the evening paper, a comfy sofa... and PING: the light bulb goes. Changing a light bulb should "
                "take a minute. But the lamp hangs way above Mr. Bowly's head, the torch keeps going off, and the "
                "drawer is full of the wrong bulbs. Jumping, a run-up, a kitchen stool, the sofa as a trampoline (the "
                "lamp cord turns out to be stretchy), the ladder (frozen to the garden path), a broom, the exercise "
                "bike and a wobbly tower of furniture... while Pidge and the chick watch every second from the window "
                "sill.\n\nHow many tries does it take Mr. Bowly to change a light bulb? All night."),
         chapters=[(0, "Home for the evening"), (28, "PING: the light bulb goes"), (38, "The TV, for some light"),
                   (50, "A candle (and a face at the window)"), (63, "The torch"), (76, "The wrong bulbs"),
                   (86, "Jumping (and a run-up)"), (96, "A kitchen stool"), (110, "The stool on the sofa"),
                   (120, "The stretchy lamp cord"), (135, "The frozen ladder"), (151, "Whacking the ice with a broom"),
                   (173, "The broom as a bulb-changer"), (183, "The exercise bike"), (207, "A tower of furniture"),
                   (229, "Higher and higher"), (260, "At the top of the tower"),
                   (270, "Light! (and down comes the tower)"), (282, "The next morning"), (293, "Light off, cold tea"),
                   (303, "The old bulb")],
         tags=["changing a light bulb", "change a light bulb", "how to change a light bulb", "light bulb",
               "light bulb cartoon", "power outage cartoon", "funny light bulb", "changing a light bulb on a tower"]),
    dict(ep=8, file="S01E08_Painting_the_Fence.mp4", artifact=(51861880565, "s01e08_painting_the_fence.py-video"),
         thumbnail="thumbnails/S01E08.jpg", publish_at="2026-12-26T16:00:00Z",   # Sat 26 Dec 9:00 pm PKT
         title="Painting the Fence: Wet Paint Fail | Funny Christmas Cartoon | Mr. Bowly Ep 8",
         intro=("Funny Christmas cartoon: painting the fence red goes wrong. Wet paint, a sausage dog's tail, a pigeon "
                "and a lot of snow. No dialogue."),
         story=("Christmas week, and Mr. Bowly has a plan: his white picket fence is going to be RED. But the tin says "
                "OPEN OTHER END (on both ends), the lid flies off onto the lamp post, and the first picket is "
                "perfect... until he steps back into the tin. Pidge walks all over the wet paint, Biscuit dips his "
                "tail in it (candy-cane stripes!), the snow sticks to it, the umbrella blows away and the hairdryer's "
                "cord is too short. Then the fairy lights won't light. And overnight, it snows...\n\n"
                "One fence. One tin of paint. A very white Christmas."),
         chapters=[(0, "A tin of red paint for the fence"), (15, "OPEN OTHER END"), (27, "POP: the lid flies off"),
                   (42, "A drip in the snow"), (52, "WET PAINT"), (65, "Pidge walks on the wet paint"),
                   (75, "Biscuit's tail in the paint"), (94, "Snow on the wet paint"), (117, "A gust of wind"),
                   (132, "The hairdryer's cord"), (147, "A Christmas robin"), (164, "The speed-paint"),
                   (180, "A candy-cane lamp post"), (190, "Done: a red fence (still wet)"), (209, "Fairy lights"),
                   (232, "One dud bulb"), (244, "It snows all night"), (261, "Christmas morning"),
                   (278, "Frozen tea"), (288, "A candy-cane fence")],
         tags=["painting the fence", "painting a fence", "wet paint", "wet paint fail", "painting fails",
               "christmas cartoon", "funny christmas cartoon", "funny christmas animated short", "fairy lights",
               "christmas robin"]),
    dict(ep=9, file="S01E09_Moving_Day.mp4", artifact=(51871791302, "s01e09_moving_day.py-video"),
         thumbnail="thumbnails/S01E09.jpg", publish_at="2026-12-27T16:00:00Z",   # Sun 27 Dec 9:00 pm PKT
         title="Sofa Won't Fit Through the Door: Moving Day Fail | Funny Cartoon | Mr. Bowly Ep 9",
         intro=("Funny cartoon: a new sofa that won't fit through the door. Push, pivot, butter, a saw... moving day "
                "goes wrong for Mr. Bowly. No dialogue."),
         story=("Boxing Day, and a spring goes BOING up through Mr. Bowly's old sofa. The paper says BOXING DAY SALE: "
                "SOFAS HALF PRICE. Out goes the old one (easy), and over the fence comes the new one: a HUGE corner "
                "sofa. It won't budge. Then it's SO comfy. Then Biscuit the sausage dog carries it like a trolley... "
                "and at the front door: straight on, BONK. End first, BONK. Up on its end, BONK - and over on top of "
                "him. Pivot... pivot... PIVOT! Butter on the door frame. And while Mr. Bowly sits and thinks, Biscuit "
                "shows him how it's done. Meanwhile Pidge's chick is learning to fly.\n\n"
                "One sofa. One door. One very long Boxing Day."),
         chapters=[(0, "Boxing Day: the old sofa goes BOING"), (22, "Out goes the old sofa (easy)"),
                   (52, "SOFA SALE: a huge corner sofa"), (62, "It won't budge (so comfy)"),
                   (84, "Biscuit, the sofa trolley"), (99, "The tape measure (YANK)"),
                   (118, "Sofa won't fit through the door"), (129, "Up on its end: TIMBER!"),
                   (139, "PIVOT! (stuck in the doorway)"), (158, "The legs off"), (173, "Butter on the door frame"),
                   (196, "Biscuit's stick, in two"), (209, "The saw"), (222, "End first: it fits!"),
                   (240, "Inside: the new sofa"), (251, "Sticky tape"), (263, "Tea, at last (stone cold)"),
                   (279, "BUY ONE GET ONE FREE"), (291, "The free one")],
         tags=["sofa won't fit through door", "couch won't fit through door", "moving a sofa", "moving sofa fail",
               "moving couch through door", "moving day cartoon", "funny moving day animation", "pivot",
               "moving furniture fails", "boxing day sale", "corner sofa"]),
]
NAMES = {e["ep"]: e["file"].split("_", 1)[1].rsplit(".", 1)[0].replace("_", " ") for e in EPISODES}


def mmss(s):
    return f"{int(s) // 60}:{int(s) % 60:02d}"


def description(e, urls=None, playlist_url=None):
    """Keyword intro (what search shows) + story + chapters + series blurb + links to the previous/next episode, the
    season and Subscribe (owner, 21 Dec: viewers who liked one should go straight on to the next) + 3 hashtags."""
    urls, n = urls or {}, e["ep"]
    links = []
    for label, k in (("Previous", n - 1), ("Next", n + 1)):
        if k in NAMES:
            links.append(f"{label}: Episode {k} - {NAMES[k]}" + (f" {urls[k]}" if urls.get(k) else " (coming soon)"))
    if playlist_url:
        links.append(f"Watch the whole series: {playlist_url}")
    links.append(f"Subscribe for a new funny cartoon every day: {SUBSCRIBE_URL}")
    chapters = "\n".join(f"{mmss(t)} {label}" for t, label in e.get("chapters", []))
    parts = [e.get("intro", ""), e["story"], f"Chapters:\n{chapters}" if chapters else "", FOOTER,
             "\n".join(links), HASHTAGS]
    return "\n\n".join(p for p in parts if p)


def tags(e):
    seen, out = set(), []
    for t in e["tags"] + BASE_TAGS:                     # (episode-specific first: they're the most relevant)
        if t.lower() not in seen:
            seen.add(t.lower())
            out.append(t)
    return out


if __name__ == "__main__":
    if "--artifacts" in sys.argv:
        for e in EPISODES:
            print(e["artifact"][0], e["artifact"][1])
