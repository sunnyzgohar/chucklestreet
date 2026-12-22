"""Mr. Bowly, Season 1 on YouTube: what goes up, with which words, and when.

Read by youtube_publish.py (GitHub only). Episode 1 goes public about 20 minutes after its upload; the others are
scheduled one a day at 9:00 pm PKT (16:00 UTC = 11:00 am New York, 4:00 pm London) - owner, 22 Dec: daily,
not weekly (the channel is new: nobody is waiting for a Saturday). Videos come from the
"Render episode" runs' artifacts (kept 14 days; 90 from E6 on), thumbnails from publish/thumbnails/ (picked 2026-12-21 from the
"Thumbnails" run's candidates). Text matches the owner's launch kit (Desktop\\Youtube\\ChuckleStreet_launch).

  python season1.py --artifacts    "run-id artifact-name" lines for the workflow to download
"""
import sys

# Umbrella channel (owner, 21 Dec): several series in different styles, Mr. Bowly is the first.
CHANNEL_DESCRIPTION = (
    "Welcome to Chuckle Street: a street full of cartoon stories, and a few disasters. Every house on the street has "
    "its own show. At Number 1 lives Mr. Bowly, the man who never looks up, in silent slapstick with no dialogue, so "
    "anyone, anywhere can laugh along. New neighbours are moving in soon with series of their own. "
    "New episodes every day.")
CHANNEL_KEYWORDS = ('"Chuckle Street" cartoon "cartoon series" "animated series" "funny cartoon" animation comedy '
                    '"Mr. Bowly" slapstick "silent comedy"')

TRAILER_EP = 1  # plays for people who visit the channel page and haven't subscribed yet
PLAYLIST_TITLE = "Mr. Bowly - Season 1"
PLAYLIST_DESCRIPTION = ("Silent slapstick from Chuckle Street. Mr. Bowly takes on ice, snow, snowmen and one very "
                        "smug pigeon. A new episode every day.")

BASE_TAGS = ["Mr. Bowly", "Chuckle Street", "funny cartoon", "cartoon comedy", "slapstick", "slapstick comedy",
             "silent comedy", "animated comedy", "funny animation", "cartoon", "no dialogue cartoon",
             "winter cartoon", "pigeon cartoon"]

FOOTER = ("Mr. Bowly is a silent slapstick cartoon from Chuckle Street. There's no dialogue, just gags, so anyone, "
          "anywhere can watch. A new episode every day.")
HASHTAGS = "#cartoon #funnycartoon #slapstick"

EPISODES = [
    dict(ep=1, file="S01E01_The_Icy_Step.mp4", artifact=(50668844907, "s01e01_icy_step.py-video"),
         thumbnail="thumbnails/S01E01.jpg", publish_at="soon",
         title="He Just Wants His Newspaper... | Mr. Bowly Ep 1 | Funny Cartoon",
         story=("Mr. Bowly only wants his morning newspaper. It's lying right there by the gate. Between him and "
                "the gate: one perfectly frozen garden path, and a pigeon who thinks this is the best show in "
                "town.\n\n12 attempts. 1 newspaper. Zero dignity."),
         extra_text=" Subscribe so you don't miss the next disaster.",
         tags=["icy path", "ice", "newspaper", "slipping on ice"]),
    dict(ep=2, file="S01E02_Snow_Shovel.mp4", artifact=(50669473545, "s01e02_snow_shovel.py-video"),
         thumbnail="thumbnails/S01E02.jpg", publish_at="soon",   # owner 21 Dec: all episodes out now (was 26 Dec)
         title="7:59 and the Bus Won't Wait | Mr. Bowly Ep 2 | Funny Cartoon",
         story=("The 8:00 bus stops just past his gate. But overnight a blizzard buried everything, and his front "
                "door now opens onto a wall of snow. Eight minutes on the clock. Fifteen ways to shovel, sweep, "
                "blow, ski and tunnel his way out, and one pigeon who keeps kicking the snow back in."),
         tags=["snow shovel", "blizzard", "snow day", "missing the bus"]),
    dict(ep=3, file="S01E03_The_Snowman.mp4", artifact=(50669213548, "s01e03_the_snowman.py-video"),
         thumbnail="thumbnails/S01E03.jpg", publish_at="soon",   # was 2 Jan
         title="Bigger Snowman, Bigger Problems | Mr. Bowly Ep 3 | Funny Cartoon",
         story=('The snowman next door has a "1st" rosette. Mr. Bowly wants a BIGGER one. Runaway snowballs, a '
                "plank ramp, a basketball shot for the head, and Biscuit, the neighbour's very long sausage dog, "
                "who would really like that carrot nose. Every time Bowly upgrades, next door's snowman gets "
                "better..."),
         tags=["snowman", "building a snowman", "sausage dog", "dachshund", "neighbours"]),
    dict(ep=4, file="S01E04_The_Peel.mp4", artifact=(50667537885, "s01e04_the_peel.py-video"),
         thumbnail="thumbnails/S01E04.jpg", publish_at="soon",   # was 9 Jan
         title="Never Trust a Pigeon With a Banana | Mr. Bowly Ep 4 | Funny Cartoon",
         story=("GRAND CAKE SALE, TODAY ONLY. Mr. Bowly wants that cake. Pidge the pigeon has a banana peel and a "
                "plan: every time Bowly gets past it, the peel is waiting for him again. Down the high street, into "
                "the bakery, and all the way home with a towering cream cake... what could go wrong?"),
         tags=["banana peel", "slipping on a banana", "cake", "bakery", "pigeon"]),
    dict(ep=5, file="S01E05_New_Year_New_Bowly.mp4", artifact=(50872653780, "s01e05_new_year.py-video"),
         thumbnail="thumbnails/S01E05.jpg", publish_at="2026-12-26T16:00:00Z",   # Sat 26 Dec 9:00 pm PKT
         title="His New Year's Resolution Lasted One Day | Mr. Bowly Ep 5 | Funny Cartoon",
         story=("New Year's morning. Mr. Bowly stretches on his doorstep, and a coat button pings off his belly. "
                "Right. That's it: GET FIT! Toe touches, jumping jacks, a jog down the high street (past half-price "
                "chocolates and a bakery that smells far too good), pull-ups and a skipping rope in the snowy park, "
                "and a brand-new exercise bike. And one pigeon watching every second of it.\n\n"
                "New year. New Bowly. Same old Bowly."),
         tags=["new year", "new year's resolution", "new years resolution", "resolution fail", "get fit",
               "workout", "exercise bike", "jogging", "chocolate", "new year cartoon"]),
    dict(ep=6, file="S01E06_Hat_Thief.mp4", artifact=(50938290657, "s01e06_hat_thief.py-video"),
         thumbnail="thumbnails/S01E06.jpg", publish_at="2026-12-22T16:00:00Z",   # Tue 22 Dec 9:00 pm PKT (was Sat 2 Jan: daily now)
         title="A Pigeon Stole His Hat | Mr. Bowly Ep 6 | Funny Cartoon",
         story=("Mr. Bowly's best bowler hat: breathed on, polished, held up to the light... and snatched right off "
                "his head by a pigeon. A superhero jump, a broom, a trail of bread crumbs, a fishing rod (he gets it "
                "back - for two seconds), a ladder, a chase to the park, snowballs, a pair of shoes, a sausage dog "
                "and an icy tree later, he finally reaches his hat. And finds out why Pidge wanted it so much.\n\n"
                "Some things matter more than a hat. (Not many.)"),
         tags=["pigeon steals hat", "pigeon", "bowler hat", "hat", "funny pigeon", "bird nest", "egg",
               "sausage dog", "dachshund", "tea cosy"]),
]
NAMES = {e["ep"]: e["file"].split("_", 1)[1].rsplit(".", 1)[0].replace("_", " ") for e in EPISODES}


def description(e, urls=None, playlist_url=None):
    """Story + footer + working links to the previous/next episode and the whole season, so a viewer who liked one
    episode can go straight on to the next (owner, 21 Dec: all episodes out at once for exactly that)."""
    urls, n = urls or {}, e["ep"]
    links = []
    for label, k in (("Previous", n - 1), ("Next", n + 1)):
        if k in NAMES:
            links.append(f"{label}: Episode {k} - {NAMES[k]}" + (f" {urls[k]}" if urls.get(k) else " (coming soon)"))
    if playlist_url:
        links.append(f"Watch the whole season: {playlist_url}")
    return f"{e['story']}\n\n{FOOTER}{e.get('extra_text', '')}\n\n" + "\n".join(links) + f"\n\n{HASHTAGS}"


def tags(e):
    return BASE_TAGS + e["tags"]


if __name__ == "__main__":
    if "--artifacts" in sys.argv:
        for e in EPISODES:
            print(e["artifact"][0], e["artifact"][1])
