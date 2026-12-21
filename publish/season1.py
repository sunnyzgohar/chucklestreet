"""Mr. Bowly, Season 1 on YouTube: what goes up, with which words, and when.

Read by youtube_publish.py (GitHub only). Episode 1 goes public about 20 minutes after its upload; the others are
scheduled for Saturdays at 9:00 pm PKT (16:00 UTC = 11:00 am New York, 4:00 pm London). Videos come from the
"Render episode" runs' artifacts (kept 14 days), thumbnails from publish/thumbnails/ (picked 2026-12-21 from the
"Thumbnails" run's candidates). Text matches the owner's launch kit (Desktop\\Youtube\\ChuckleStreet_launch).

  python season1.py --artifacts    "run-id artifact-name" lines for the workflow to download
"""
import sys

CHANNEL_DESCRIPTION = (
    "Welcome to Chuckle Street, a street full of stories and a few disasters. It's home to Mr. Bowly, the man who "
    "never looks up: silent slapstick cartoons with no dialogue, so anyone, anywhere can laugh along. "
    "A new episode every Saturday.")
CHANNEL_KEYWORDS = ('"Mr. Bowly" "Chuckle Street" cartoon "funny cartoon" slapstick "silent comedy" animation '
                    'comedy "cartoon comedy"')

TRAILER_EP = 1  # plays for people who visit the channel page and haven't subscribed yet
PLAYLIST_TITLE = "Mr. Bowly - Season 1"
PLAYLIST_DESCRIPTION = ("Silent slapstick from Chuckle Street. Mr. Bowly takes on ice, snow, snowmen and one very "
                        "smug pigeon. A new episode every Saturday.")

BASE_TAGS = ["Mr. Bowly", "Chuckle Street", "funny cartoon", "cartoon comedy", "slapstick", "slapstick comedy",
             "silent comedy", "animated comedy", "funny animation", "cartoon", "no dialogue cartoon",
             "winter cartoon", "pigeon cartoon"]

FOOTER = ("Mr. Bowly is a silent slapstick cartoon from Chuckle Street. There's no dialogue, just gags, so anyone, "
          "anywhere can watch. A new episode every Saturday.")
HASHTAGS = "#cartoon #funnycartoon #slapstick"

EPISODES = [
    dict(ep=1, file="S01E01_The_Icy_Step.mp4", artifact=(50668844907, "s01e01_icy_step.py-video"),
         thumbnail="thumbnails/S01E01.jpg", publish_at="soon",
         title="He Just Wants His Newspaper... | Mr. Bowly Ep 1 | Funny Cartoon",
         story=("Mr. Bowly only wants his morning newspaper. It's lying right there by the gate. Between him and "
                "the gate: one perfectly frozen garden path, and a pigeon who thinks this is the best show in "
                "town.\n\n12 attempts. 1 newspaper. Zero dignity."),
         links="Next: Episode 2 - Snow Shovel",
         extra_text=" Subscribe so you don't miss the next disaster.",
         tags=["icy path", "ice", "newspaper", "slipping on ice"]),
    dict(ep=2, file="S01E02_Snow_Shovel.mp4", artifact=(50669473545, "s01e02_snow_shovel.py-video"),
         thumbnail="thumbnails/S01E02.jpg", publish_at="2026-12-26T16:00:00Z",
         title="7:59 and the Bus Won't Wait | Mr. Bowly Ep 2 | Funny Cartoon",
         story=("The 8:00 bus stops just past his gate. But overnight a blizzard buried everything, and his front "
                "door now opens onto a wall of snow. Eight minutes on the clock. Fifteen ways to shovel, sweep, "
                "blow, ski and tunnel his way out, and one pigeon who keeps kicking the snow back in."),
         links="Previous: Episode 1 - The Icy Step\nNext: Episode 3 - The Snowman",
         tags=["snow shovel", "blizzard", "snow day", "missing the bus"]),
    dict(ep=3, file="S01E03_The_Snowman.mp4", artifact=(50669213548, "s01e03_the_snowman.py-video"),
         thumbnail="thumbnails/S01E03.jpg", publish_at="2027-01-02T16:00:00Z",
         title="Bigger Snowman, Bigger Problems | Mr. Bowly Ep 3 | Funny Cartoon",
         story=('The snowman next door has a "1st" rosette. Mr. Bowly wants a BIGGER one. Runaway snowballs, a '
                "plank ramp, a basketball shot for the head, and Biscuit, the neighbour's very long sausage dog, "
                "who would really like that carrot nose. Every time Bowly upgrades, next door's snowman gets "
                "better..."),
         links="Previous: Episode 2 - Snow Shovel\nNext: Episode 4 - The Peel",
         tags=["snowman", "building a snowman", "sausage dog", "dachshund", "neighbours"]),
    dict(ep=4, file="S01E04_The_Peel.mp4", artifact=(50667537885, "s01e04_the_peel.py-video"),
         thumbnail="thumbnails/S01E04.jpg", publish_at="2027-01-09T16:00:00Z",
         title="Never Trust a Pigeon With a Banana | Mr. Bowly Ep 4 | Funny Cartoon",
         story=("GRAND CAKE SALE, TODAY ONLY. Mr. Bowly wants that cake. Pidge the pigeon has a banana peel and a "
                "plan: every time Bowly gets past it, the peel is waiting for him again. Down the high street, into "
                "the bakery, and all the way home with a towering cream cake... what could go wrong?"),
         links="Previous: Episode 3 - The Snowman",
         tags=["banana peel", "slipping on a banana", "cake", "bakery", "pigeon"]),
]


def description(e):
    return f"{e['story']}\n\n{FOOTER}{e.get('extra_text', '')}\n\n{e['links']}\n\n{HASHTAGS}"


def tags(e):
    return BASE_TAGS + e["tags"]


if __name__ == "__main__":
    if "--artifacts" in sys.argv:
        for e in EPISODES:
            print(e["artifact"][0], e["artifact"][1])
