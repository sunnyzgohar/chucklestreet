"""Shorts cut from the Mr. Bowly episodes - one gag each, 11-31 s, picked from the beat lists and contact sheets
(2026-12-21, owner: "make sure that it reaches to people" -> daily Shorts; E2-E5 batch added 2026-12-22).

The publisher uploads one Short a day, the FIRST one in this list that isn't on the channel yet and whose episode is
already public - so the order below is the posting order. Episode 5's New Year Shorts sit near the top (Ep 5 went
public on 22 Dec), then Episode 6's (it airs 22 Dec, 9 pm PKT - one episode a DAY since then); after them, the
other episodes take turns.

start/end = seconds in the episode; the square follows Bowly by itself (shorts.py) - "follow" names someone else to
keep in the square too (an actor's name or a fixed x in the set, 0-1600), "cx" pins a fixed square instead (0 left ..
1 right of the 16:9 frame); hook = the line on screen; title = the YouTube title (with #shorts) - titles must stay
unique: the publisher recognises a Short on the channel by its title.
"""

SHORTS = [
    dict(id="e1_kettle", ep=1, start=199.5, end=221.5,               # public since 21 Dec
         hook="HOT WATER ON AN ICY PATH...\nWHAT COULD GO WRONG?",
         title="Hot water on an icy path... what could go wrong? #shorts #cartoon"),

    # ---- Episode 5 (public since 22 Dec)
    dict(id="e5_crack", ep=5, start=21.0, end=46.7,
         hook="NEW YEAR'S RESOLUTION:\nGET FIT!",
         title="New Year's resolution: GET FIT. Day 1, minute 1... #shorts #funnycartoon"),
    dict(id="e5_bike", ep=5, start=244.1, end=266.6,
         hook="DAY 1 ON THE NEW\nEXERCISE BIKE",
         title="Day 1 on the new exercise bike #shorts #funnycartoon"),
    dict(id="e5_temptation", ep=5, start=75.1, end=105.7,
         hook="DAY 1 OF THE DIET:\nJOGGING DOWN THE HIGH STREET",
         title="Day 1 of the diet: jogging past the chocolate shop... and the bakery #shorts #funnycartoon"),
    dict(id="e5_tv_crack", ep=5, start=226.3, end=244.1,
         hook="FOLLOWING THE\nTV WORKOUT",
         title="Following the TV workout... #shorts #funnycartoon"),
    dict(id="e5_rope", ep=5, start=146.2, end=171.4, follow=["bowly", "biscuit"],
         hook="SKIPPING ROPE...\nFASTER... FASTER...",
         title="Skipping rope in the snow: faster... FASTER... #shorts #funnycartoon"),
    dict(id="e5_pullup", ep=5, start=131.3, end=146.2,
         hook="ONE PULL-UP.\nJUST ONE.",
         title="Just one pull-up... #shorts #funnycartoon"),

    # ---- Episode 6 (public from 22 Dec, 9 pm PKT)
    dict(id="e6_snatch", ep=6, start=9.0, end=27.0,
         hook="THE PIGEON STOLE\nHIS BEST HAT",
         title="The pigeon stole his best hat #shorts #funnycartoon"),
    dict(id="e6_egg", ep=6, start=246.0, end=274.3,
         hook="WHAT'S INSIDE\nHIS HAT?!",
         title="He finally got his hat back... and found THIS inside #shorts #funnycartoon"),
    dict(id="e6_rod", ep=6, start=96.0, end=114.4,
         hook="FISHING FOR\nHIS HAT",
         title="Fishing for his hat... it worked for two seconds #shorts #funnycartoon"),
    dict(id="e6_broom", ep=6, start=52.8, end=62.9,
         hook="HE GOT HIS HAT BACK...\nSORT OF",
         title="He got his hat back... sort of #shorts #funnycartoon"),
    dict(id="e6_shoes", ep=6, start=174.8, end=202.8, follow=["bowly", "biscuit"],
         hook="NEVER THROW YOUR SHOE\nAT A PIGEON",
         title="Never throw your shoe at a pigeon #shorts #funnycartoon"),
    dict(id="e6_ladder", ep=6, start=114.4, end=141.6,
         hook="UP THE LADDER...\nDOWN THE LADDER...",
         title="Up the ladder. Down the ladder. Up the ladder... #shorts #funnycartoon"),
    dict(id="e6_cosy", ep=6, start=274.5, end=300.2,
         hook="HIS NEW HAT",
         title="His new hat. The pigeon has noticed. #shorts #funnycartoon"),

    # ---- Episode 7 (public from 23 Dec, 9 pm PKT)
    dict(id="e7_tower", ep=7, start=259.5, end=279.5,
         hook="CHANGING A LIGHT BULB\nTHE HARD WAY",
         title="Changing a light bulb the hard way #shorts #funnycartoon"),
    dict(id="e7_stool_sofa", ep=7, start=95.7, end=117.0,
         hook="A STOOL ON THE SOFA...\nWHAT COULD GO WRONG?",
         title="A stool on the sofa to change a light bulb... what could go wrong? #shorts #funnycartoon"),
    dict(id="e7_torch", ep=7, start=63.0, end=76.5,
         hook="NEVER LOOK INTO\nA TORCH",
         title="Never look into a torch to see if it works #shorts #funnycartoon"),
    dict(id="e7_swing", ep=7, start=116.9, end=131.5,
         hook="THE LAMP CORD\nIS STRETCHY",
         title="Turns out the lamp cord is stretchy #shorts #funnycartoon"),
    dict(id="e7_bike", ep=7, start=183.2, end=205.5,
         hook="STANDING ON AN\nEXERCISE BIKE",
         title="Standing on an exercise bike to change a light bulb #shorts #funnycartoon"),
    dict(id="e7_ladder", ep=7, start=134.9, end=162.0,
         hook="THE LADDER IS FROZEN\nTO THE PATH",
         title="The ladder is frozen to the garden path #shorts #funnycartoon"),
    dict(id="e7_morning", ep=7, start=282.2, end=308.0,
         hook="HE FINALLY CHANGED\nTHE LIGHT BULB...",
         title="He finally changed the light bulb... then the morning paper came #shorts #funnycartoon"),

    # ---- Episode 8 (public from 26 Dec, 9 pm PKT)
    dict(id="e8_lid", ep=8, start=13.5, end=34.0,
         hook="OPENING A TIN\nOF PAINT...",
         title="Opening a tin of paint... OPEN OTHER END #shorts #funnycartoon"),
    dict(id="e8_dog", ep=8, start=75.0, end=94.5, follow=["bowly", "biscuit"],
         hook="THE DOG'S TAIL WENT\nIN THE PAINT",
         title="The dog's tail went in the paint #shorts #funnycartoon"),
    dict(id="e8_tin", ep=8, start=40.0, end=53.0,
         hook="STEPPING BACK TO ADMIRE\nTHE PAINT JOB...",
         title="Stepping back to admire the paint job... #shorts #funnycartoon"),
    dict(id="e8_robin", ep=8, start=143.0, end=156.0, follow=["bowly", "pidge"],
         hook="HAIRDRYER vs.\nWET PAINT",
         title="Hairdryer vs. wet paint (and a pigeon) #shorts #funnycartoon"),
    dict(id="e8_speed", ep=8, start=164.5, end=190.5,
         hook="SPEED-PAINTING\nTHE FENCE",
         title="Speed-painting the fence #shorts #funnycartoon"),
    dict(id="e8_lights", ep=8, start=225.0, end=244.0,
         hook="CHRISTMAS LIGHTS:\nONE DUD BULB",
         title="Christmas lights: one dud bulb and the whole string's out #shorts #funnycartoon"),
    dict(id="e8_morning", ep=8, start=261.0, end=287.0,
         hook="HE PAINTED THE FENCE\nRED FOR CHRISTMAS...",
         title="He painted the fence red for Christmas... then it snowed #shorts #funnycartoon"),

    # ---- Episode 9 (public from 27 Dec, 9 pm PKT)
    dict(id="e9_door", ep=9, start=118.0, end=139.4,
         hook="NEW SOFA.\nSAME OLD DOOR.",
         title="New sofa won't fit through the door #shorts #funnycartoon"),
    dict(id="e9_pivot", ep=9, start=139.4, end=158.4,
         hook="PIVOT!\nPIVOT! PIVOT!",
         title="Pivot! Pivot! PIVOT! Getting a sofa through the door #shorts #funnycartoon"),
    dict(id="e9_butter", ep=9, start=173.2, end=198.4,
         hook="BUTTER ON THE DOOR FRAME\nSO THE SOFA SLIDES IN...",
         title="Butter on the door frame so the sofa slides in... #shorts #funnycartoon"),
    dict(id="e9_trolley", ep=9, start=84.4, end=99.4, follow=["bowly", "biscuit"],
         hook="THE SAUSAGE DOG\nCARRIED HIS SOFA",
         title="A sausage dog carried his sofa... until he saw a pigeon #shorts #funnycartoon"),
    dict(id="e9_stick", ep=9, start=196.6, end=211.0, follow=["bowly", "biscuit"],
         hook="THE DOG KNEW HOW\nTO GET IT THROUGH",
         title="The sausage dog knew how to get it through #shorts #funnycartoon"),
    dict(id="e9_tape", ep=9, start=99.4, end=118.0,
         hook="NEVER HOOK A TAPE MEASURE\nON YOUR FRONT DOOR",
         title="Never hook a tape measure on your front door #shorts #funnycartoon"),
    dict(id="e9_free", ep=9, start=279.0, end=298.2,
         hook="BUY ONE\nGET ONE FREE...",
         title="Buy one, get one free... he didn't want the second sofa #shorts #funnycartoon"),

    # ---- Episodes 1-4 (public), taking turns
    dict(id="e2_vacuum", ep=2, start=202.1, end=228.2,
         hook="HE TRIED TO VACUUM\nTHE SNOW AWAY",
         title="He tried to vacuum the snow away... then the pigeons came #shorts #funnycartoon"),
    dict(id="e4_lamppost", ep=4, start=31.0, end=49.1,
         hook="HE SAW THE\nBANANA PEEL...",
         title="He saw the banana peel... #shorts #funnycartoon"),
    dict(id="e3_rollover", ep=3, start=19.8, end=41.7,
         hook="BUILDING A SNOWMAN:\nHOW HARD CAN IT BE?",
         title="Building a snowman: how hard can it be? #shorts #funnycartoon"),
    dict(id="e1_magnet", ep=1, start=259.0, end=277.5,
         hook="HE BROUGHT A\nGIANT MAGNET",
         title="He brought a GIANT magnet to get his newspaper #shorts #funnycartoon"),
    dict(id="e2_umbrella", ep=2, start=246.8, end=270.5,
         hook="FLOATING DOWN\nWITH AN UMBRELLA",
         title="Floating down from the roof with an umbrella... #shorts #funnycartoon"),
    dict(id="e4_minefield", ep=4, start=173.5, end=195.2,
         hook="THE PIGEON'S REVENGE:\nA CRATE OF BANANAS",
         title="The pigeon's revenge: a whole crate of bananas #shorts #funnycartoon"),
    dict(id="e3_basketball", ep=3, start=124.8, end=147.6,
         hook="THE SNOWMAN'S HEAD:\n3 SHOTS",
         title="Shooting the snowman's head like a basketball #shorts #funnycartoon"),
    dict(id="e1_sledge", ep=1, start=143.0, end=163.0,
         hook="TEA TRAY SLEDGE\nTO THE NEWSPAPER",
         title="Tea tray sledge to the newspaper #shorts #funnycartoon"),
    dict(id="e2_snowblower", ep=2, start=157.4, end=177.5,
         hook="THE RUNAWAY\nSNOW-BLOWER",
         title="His snow-blower had other plans #shorts #funnycartoon"),
    dict(id="e4_kick", ep=4, start=68.6, end=88.1,
         hook="NEVER KICK A\nBANANA PEEL",
         title="Never kick a banana peel #shorts #funnycartoon"),
    dict(id="e3_chase", ep=3, start=185.3, end=214.0, follow=["bowly", "biscuit"],
         hook="THE SAUSAGE DOG WANTS\nTHE CARROT NOSE",
         title="The sausage dog wants the snowman's carrot nose #shorts #funnycartoon"),
    dict(id="e1_pogo", ep=1, start=163.3, end=180.3,
         hook="POGO STICK\nVS. ICE",
         title="Pogo stick vs. ice #shorts #funnycartoon"),
    dict(id="e2_rackets", ep=2, start=270.5, end=290.4,
         hook="TENNIS RACKETS\nAS SNOWSHOES?",
         title="Tennis rackets as snowshoes? #shorts #funnycartoon"),
    dict(id="e4_magnifier", ep=4, start=105.3, end=123.6,
         hook="CHECKING EVERY STEP\nFOR BANANA PEELS",
         title="Checking every single step for banana peels #shorts #funnycartoon"),
    dict(id="e3_chilli", ep=3, start=236.9, end=251.5, follow=["bowly", "biscuit"],
         hook="THE DOG KEEPS STEALING\nTHE CARROT NOSE...",
         title="The dog kept stealing the snowman's carrot nose... so he used a chilli #shorts #funnycartoon"),
    dict(id="e1_avalanche", ep=1, start=246.5, end=258.7,
         hook="NEVER THROW A SNOWBALL\nAT YOUR OWN ROOF",
         title="Never throw a snowball at your own roof #shorts #funnycartoon"),
    dict(id="e2_shovel", ep=2, start=26.8, end=56.3,
         hook="EVERY SHOVELFUL\nCOMES BACK...",
         title="Every shovelful of snow comes right back... #shorts #funnycartoon"),
    dict(id="e4_trolley", ep=4, start=88.1, end=105.3,
         hook="THE STANDING\nLONG JUMP",
         title="The standing long jump over a banana peel #shorts #funnycartoon"),
    dict(id="e3_topple", ep=3, start=281.0, end=294.2,
         hook="ONE MORE BALL\nON TOP...",
         title="Just one more ball on top... #shorts #funnycartoon"),
    dict(id="e1_cushions", ep=1, start=180.5, end=199.2,
         hook="CUSHIONS ON ICE?!",
         title="Cushions on ice?! #shorts #funnycartoon"),
    dict(id="e4_cherry", ep=4, start=154.3, end=173.5, follow=["bowly", "pidge"],
         hook="THE PIGEON WANTS\nTHE CHERRY",
         title="The pigeon wants the cherry on his cake #shorts #funnycartoon"),
    dict(id="e2_bus", ep=2, start=340.6, end=365.1,
         hook="HE DUG ALL THE WAY\nTO THE 8:00 BUS...",
         title="He dug all the way to the 8:00 bus... then he checked his watch #shorts #funnycartoon"),
    dict(id="e3_giant", ep=3, start=316.0, end=336.6, follow=["bowly", 1384.0],
         hook="HIS SNOWMAN vs.\nTHE NEIGHBOUR'S",
         title="He built a GIANT snowman to beat the neighbour's... #shorts #funnycartoon"),
    dict(id="e1_waltz", ep=1, start=38.3, end=66.0,
         hook="HOW NOT TO WALK\nON ICE",
         title="How NOT to walk on ice #shorts #funnycartoon"),
    dict(id="e4_doormat", ep=4, start=268.0, end=296.7,
         hook="HE GOT THE CAKE\nALL THE WAY HOME...",
         title="He got the cake all the way home... #shorts #funnycartoon"),
    dict(id="e1_gust", ep=1, start=298.0, end=326.0,
         hook="HE FINALLY GOT\nTHE PAPER... ALMOST",
         title="He finally got the newspaper... almost #shorts #funnycartoon"),
]

EPISODE_NAMES = {1: "The Icy Step", 2: "Snow Shovel", 3: "The Snowman", 4: "The Peel", 5: "New Year, New Bowly",
                 6: "Hat Thief", 7: "The Lightbulb", 8: "Painting the Fence", 9: "Moving Day"}

# Uploading Shorts needs Chuckle Street's own Google Cloud project (its own daily upload allowance): on the shared
# "grandma-pipeline" project, daily Shorts would starve the Grandma and Kakarotz uploads. Own project since 21 Dec.
SHORTS_ENABLED = True     # switched on 2026-12-21 10 pm PKT: Chuckle Street now uploads through its own project
SLOT_HOUR_UTC = 14        # a Short a day at 7:00 pm PKT (9:00 am New York)
HOLD = set()              # Short ids that must NOT be published (the safety net leaves them private)


def description(short, episode_url):
    """SEO (owner, 22 Dec - a ground rule): keywords first (funny cartoon short, slapstick, no dialogue), then the
    full episode, Subscribe, hashtags."""
    name = EPISODE_NAMES[short["ep"]]
    link = f"\n\nWatch the full episode: {episode_url}" if episode_url else ""
    return (f"Funny cartoon short from Mr. Bowly, Episode {short['ep']} - {name}: silent slapstick comedy with no "
            f"dialogue, from Chuckle Street.{link}\n\n"
            "Subscribe for a new funny cartoon every day: https://www.youtube.com/@ChuckleStreetz?sub_confirmation=1"
            "\n\n#shorts #funnycartoon #cartoon #animation #comedy")


TAGS = ["funny cartoon", "funny cartoon shorts", "cartoon shorts", "comedy animation shorts", "funny animation shorts",
        "slapstick cartoon", "silent cartoon comedy", "cartoons without dialogue", "cartoon", "animation", "shorts",
        "Mr. Bowly", "Chuckle Street"]
