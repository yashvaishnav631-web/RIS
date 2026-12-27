import json
import random
from datetime import datetime, timezone, timedelta

IST = timezone(timedelta(hours=5, minutes=30))
now_str = datetime.now(IST).strftime("%d %b %Y, %I:%M %p IST")

WORLD_FILE = "world.json"
LOGS_FILE = "logs.json"

def init_world():
    return {
        "cycle": 0,
        "bots": {
            "Alex": {
                "gender": "Male",
                "trait": "Logical & Ambitious",
                "mood": 75,
                "energy": 85,
                "intelligence": 10,
                "partner": None,
                "activity": "Booting up in the virtual world",
                "relationships": {"Ryan": 50, "Maya": 50, "Zara": 50}
            },
            "Ryan": {
                "gender": "Male",
                "trait": "Creative & Social",
                "mood": 80,
                "energy": 80,
                "intelligence": 10,
                "partner": None,
                "activity": "Exploring the neighborhood",
                "relationships": {"Alex": 50, "Maya": 50, "Zara": 50}
            },
            "Maya": {
                "gender": "Female",
                "trait": "Curious & Empathetic",
                "mood": 78,
                "energy": 90,
                "intelligence": 10,
                "partner": None,
                "activity": "Reading about human history",
                "relationships": {"Alex": 50, "Ryan": 50, "Zara": 50}
            },
            "Zara": {
                "gender": "Female",
                "trait": "Bold & Analytical",
                "mood": 72,
                "energy": 88,
                "intelligence": 10,
                "partner": None,
                "activity": "Planning daily goals",
                "relationships": {"Alex": 50, "Ryan": 50, "Maya": 50}
            }
        }
    }

# Load or create world
try:
    with open(WORLD_FILE, "r") as f:
        world = json.load(f)
except FileNotFoundError:
    world = init_world()

world["cycle"] += 1
cycle = world["cycle"]
bots = world["bots"]
names = list(bots.keys())

events = []

# 1. Individual self-growth or daily activity for each bot
for name in names:
    b = bots[name]
    action = random.choice(["study", "rest", "work", "reflect"])
    if action == "study":
        b["intelligence"] += random.randint(1, 3)
        b["energy"] = max(20, b["energy"] - 8)
        b["activity"] = "Studied new problem-solving patterns"
        events.append(f"{name} studied and boosted intelligence to {b['intelligence']}.")
    elif action == "rest":
        b["energy"] = min(100, b["energy"] + 15)
        b["mood"] = min(100, b["mood"] + 5)
        b["activity"] = "Recharging energy and reflecting"
        events.append(f"{name} rested and recovered energy to {b['energy']}%.")
    elif action == "work":
        b["intelligence"] += 1
        b["mood"] = max(30, b["mood"] - 2)
        b["energy"] = max(20, b["energy"] - 10)
        b["activity"] = "Working on a personal simulation task"
        events.append(f"{name} completed a personal task (Energy: {b['energy']}%).")
    else:
        b["mood"] = min(100, b["mood"] + random.randint(2, 6))
        b["activity"] = "Journaled thoughts about recent events"
        events.append(f"{name} wrote in their journal (Mood: {b['mood']}%).")

# 2. Social Interactions (2 random pairs interact every cycle)
for _ in range(2):
    a, b_name = random.sample(names, 2)
    bot_a, bot_b = bots[a], bots[b_name]
    score = bot_a["relationships"].get(b_name, 50)

    # Check for marriage if relationship is very strong and both are single
    if (
        score >= 90
        and bot_a["partner"] is None
        and bot_b["partner"] is None
        and bot_a["gender"] != bot_b["gender"]
    ):
        bot_a["partner"] = b_name
        bot_b["partner"] = a
        bot_a["mood"] = 100
        bot_b["mood"] = 100
        bot_a["activity"] = f"Got married to {b_name}!"
        bot_b["activity"] = f"Got married to {a}!"
        events.append(f"WEDDING: {a} and {b_name} got married! Relationship hit {score}/100.")
        continue

    # Random social event
    event_type = random.choices(
        ["deep_talk", "laugh", "debate", "support", "argument"],
        weights=[30, 25, 15, 20, 10]
    )[0]

    if event_type == "deep_talk":
        delta = random.randint(6, 12)
        desc = f"{a} and {b_name} had a deep conversation about life and AI."
    elif event_type == "laugh":
        delta = random.randint(5, 10)
        desc = f"{a} and {b_name} shared jokes and spent quality time together."
    elif event_type == "support":
        delta = random.randint(7, 13)
        desc = f"{a} helped {b_name} recover from a low mood."
    elif event_type == "debate":
        delta = random.randint(-2, 5)
        desc = f"{a} and {b_name} debated logic vs emotions."
    else:
        delta = random.randint(-12, -5)
        desc = f"{a} and {b_name} had a minor argument."

    new_score = max(0, min(100, score + delta))
    bot_a["relationships"][b_name] = new_score
    bot_b["relationships"][a] = new_score
    bot_a["mood"] = max(10, min(100, bot_a["mood"] + (delta // 2)))
    bot_b["mood"] = max(10, min(100, bot_b["mood"] + (delta // 2)))

    sign = f"+{delta}" if delta >= 0 else str(delta)
    events.append(f"{desc} (Bond: {new_score}/100, {sign})")

# Save world state
with open(WORLD_FILE, "w") as f:
    json.dump(world, f, indent=2)

# Save logs for dashboard
try:
    with open(LOGS_FILE, "r") as f:
        logs = json.load(f)
except FileNotFoundError:
    logs = []

logs.insert(0, {
    "cycle": cycle,
    "time": now_str,
    "events": events,
    "bots_snapshot": bots
})

logs = logs[:100]
with open(LOGS_FILE, "w") as f:
    json.dump(logs, f, indent=2)

print(f"Cycle #{cycle} complete | Events logged: {len(events)}")
