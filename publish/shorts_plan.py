"""Shorts cut from the Mr. Bowly episodes - one gag each, 12-35 s, picked from the beat lists and contact sheets
(2026-12-21, owner: "make sure that it reaches to people" -> daily Shorts). A Short only goes public after its
episode is public, so the first batch comes from Episode 1.

start/end = seconds in the episode; cx = where the square crop sits across the 16:9 frame (0 left .. 1 right,
0.5 = the aired camera's centre); hook = the line on screen; title = the YouTube title (with #shorts).
"""

SHORTS = [
    dict(id="e1_kettle", ep=1, start=199.5, end=221.5, cx=0.5,
         hook="HOT WATER ON AN ICY PATH...\nWHAT COULD GO WRONG?",
         title="Hot water on an icy path... what could go wrong? #shorts #cartoon"),
    dict(id="e1_magnet", ep=1, start=259.0, end=277.5, cx=0.3,   # 0.5 cut Bowly off at the left edge
         hook="HE BROUGHT A\nGIANT MAGNET",
         title="He brought a GIANT magnet to get his newspaper #shorts #cartoon"),
    dict(id="e1_sledge", ep=1, start=143.0, end=163.0, cx=0.5,
         hook="TEA TRAY SLEDGE\nTO THE NEWSPAPER",
         title="Tea tray sledge to the newspaper #shorts #cartoon"),
    dict(id="e1_pogo", ep=1, start=163.3, end=180.3, cx=0.5,
         hook="POGO STICK\nVS. ICE",
         title="Pogo stick vs. ice #shorts #cartoon"),
    dict(id="e1_avalanche", ep=1, start=246.5, end=258.7, cx=0.5,
         hook="NEVER THROW A SNOWBALL\nAT YOUR OWN ROOF",
         title="Never throw a snowball at your own roof #shorts #cartoon"),
    dict(id="e1_cushions", ep=1, start=180.5, end=199.2, cx=0.5,
         hook="CUSHIONS ON ICE?!",
         title="Cushions on ice?! #shorts #cartoon"),
    dict(id="e1_waltz", ep=1, start=38.3, end=66.0, cx=0.5,
         hook="HOW NOT TO WALK\nON ICE",
         title="How NOT to walk on ice #shorts #cartoon"),
    dict(id="e1_gust", ep=1, start=298.0, end=326.0, cx=0.5,
         hook="HE FINALLY GOT\nTHE PAPER... ALMOST",
         title="He finally got the newspaper... almost #shorts #cartoon"),
]

EPISODE_NAMES = {1: "The Icy Step", 2: "Snow Shovel", 3: "The Snowman", 4: "The Peel"}

# Uploading Shorts needs Chuckle Street's own Google Cloud project (its own daily upload allowance): on the shared
# "grandma-pipeline" project, daily Shorts would starve the Grandma and Kakarotz uploads. Own project since 21 Dec.
SHORTS_ENABLED = True     # switched on 2026-12-21 10 pm PKT: Chuckle Street now uploads through its own project
SLOT_HOUR_UTC = 14        # a Short a day at 7:00 pm PKT (9:00 am New York)
HOLD = set()              # Short ids that must NOT be published (the safety net leaves them private)


def description(short, episode_url):
    name = EPISODE_NAMES[short["ep"]]
    link = f"\nFull episode: {episode_url}" if episode_url else ""
    return (f"From Mr. Bowly, Episode {short['ep']} - {name}.{link}\n\n"
            "Mr. Bowly is a silent slapstick cartoon from Chuckle Street: no dialogue, just gags. "
            "A new episode every Saturday.\n\n#shorts #cartoon #funnycartoon #slapstick")


TAGS = ["Mr. Bowly", "Chuckle Street", "shorts", "funny cartoon", "cartoon", "slapstick", "silent comedy",
        "animation", "funny animation"]
