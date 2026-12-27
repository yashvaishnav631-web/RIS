import json
import random
import math
from datetime import datetime, timezone, timedelta

IST = timezone(timedelta(hours=5, minutes=30))
now_str = datetime.now(IST).strftime("%d %b %Y, %I:%M %p IST")

BRAIN_FILE = "brain.json"
LOGS_FILE = "logs.json"

def target_formula(x):
    return 3.5 * math.sin(x) + 1.2 * (x ** 2) - 4.0 * x + 2.5

def predict(x, weights):
    w0, w1, w2, w3 = weights
    return w0 * math.sin(x) + w1 * (x ** 2) + w2 * x + w3

def evaluate_weights(weights, focus_points=None):
    # Base test points from 0.1 to 5.0
    test_points = [i / 10.0 for i in range(1, 51)]
    if focus_points:
        # Double-weight the points where the bot previously made the biggest mistakes
        test_points.extend(focus_points)

    total_error = 0.0
    worst_point = None
    worst_err = -1.0

    for x in test_points:
        err = abs(target_formula(x) - predict(x, weights))
        total_error += err
        if err > worst_err:
            worst_err = err
            worst_point = round(x, 2)

    avg_error = total_error / len(test_points)
    score = max(0.0, 100.0 - (avg_error * 2))
    return round(score, 4), round(avg_error, 4), worst_point, round(worst_err, 4)

# --- LOAD OR INITIALIZE LIVING BRAIN ---
try:
    with open(BRAIN_FILE, "r") as f:
        brain = json.load(f)
except FileNotFoundError:
    brain = {
        "generation": 0,
        "weights": [0.0, 0.0, 0.0, 0.0],
        "best_score": 0.0,
        "best_error": 999.0,
        "stagnation_count": 0,
        "weak_points": [],
        "total_trials": 0,
        "total_promotions": 0
    }

current_gen = brain["generation"] + 1
best_weights = brain["weights"]
weak_points = brain.get("weak_points", [])
stagnation = brain.get("stagnation_count", 0)

old_score, old_error, worst_x, worst_err = evaluate_weights(best_weights, weak_points)

# --- ADAPTIVE STRATEGY (Learns how to learn) ---
if stagnation >= 3:
    mode = "EXPLORATION BOOST (Unstuck Mode)"
    mutation_strength = 0.6
    thought = f"Stagnated for {stagnation} cycles. Triggering high-variance mutation to escape local optimum."
elif old_score < 70:
    mode = "RAPID DISCOVERY"
    mutation_strength = 0.8
    thought = f"Accuracy is low ({old_score}%). Exploring wide weight space to learn general curve shape."
elif old_score < 95:
    mode = "TARGETED REFINEMENT"
    mutation_strength = 0.15
    thought = f"Focusing mutations to reduce error around weak point x={worst_x} (err={worst_err})."
else:
    mode = "MICRO-PRECISION"
    mutation_strength = 0.02
    thought = f"High accuracy achieved ({old_score}%). Performing micro-adjustments for near-zero error."

# --- RUN 150 MUTATION TRIALS ---
trials_per_cycle = 150
best_cand_weights = list(best_weights)
best_cand_score = old_score
best_cand_error = old_error
best_cand_worst_x = worst_x
best_cand_worst_err = worst_err

promoted = False
improved_count = 0
rejected_count = 0
sample_trials = []

for trial in range(1, trials_per_cycle + 1):
    candidate = [w + random.uniform(-mutation_strength, mutation_strength) for w in best_cand_weights]
    score, err, w_x, w_err = evaluate_weights(candidate, weak_points)

    if trial <= 3 or score > best_cand_score:
        sample_trials.append({
            "trial": trial,
            "score": score,
            "error": err,
            "result": "PROMOTED" if score > best_cand_score else "REJECTED"
        })

    if score > best_cand_score:
        best_cand_score = score
        best_cand_error = err
        best_cand_weights = candidate
        best_cand_worst_x = w_x
        best_cand_worst_err = w_err
        promoted = True
        improved_count += 1
    else:
        rejected_count += 1

# --- UPDATE MEMORY FROM MISTAKES ---
if best_cand_worst_x not in weak_points:
    weak_points.append(best_cand_worst_x)
weak_points = weak_points[-5:]  # Remember last 5 hardest points

brain["generation"] = current_gen
brain["weak_points"] = weak_points
brain["total_trials"] = brain.get("total_trials", 0) + trials_per_cycle

if promoted:
    brain["weights"] = [round(w, 5) for w in best_cand_weights]
    brain["best_score"] = best_cand_score
    brain["best_error"] = best_cand_error
    brain["stagnation_count"] = 0
    brain["total_promotions"] = brain.get("total_promotions", 0) + 1
    status = "EVOLVED"
    summary = (
        f"Learned from mistakes! Score jumped from {old_score}% to {best_cand_score}%. "
        f"Found {improved_count} better mutation(s), rejected {rejected_count}."
    )
    next_goal = f"Next cycle will prioritize weak point x={best_cand_worst_x} (current error: {best_cand_worst_err})."
else:
    brain["stagnation_count"] = stagnation + 1
    status = "STABLE"
    summary = f"Tested {trials_per_cycle} mutations in {mode}. No candidate beat {old_score}%."
    next_goal = f"Stagnation count: {brain['stagnation_count']}. Preparing stronger mutation if stuck."

with open(BRAIN_FILE, "w") as f:
    json.dump(brain, f, indent=2)

# --- UPDATE LOGS ---
try:
    with open(LOGS_FILE, "r") as f:
        logs = json.load(f)
except FileNotFoundError:
    logs = []

logs.insert(0, {
    "generation": current_gen,
    "time": now_str,
    "old_score": old_score,
    "new_score": brain["best_score"],
    "error": brain["best_error"],
    "status": status,
    "mode": mode,
    "thought": thought,
    "worst_point": best_cand_worst_x,
    "worst_error": best_cand_worst_err,
    "weak_points": weak_points,
    "mutation_strength": mutation_strength,
    "improved_count": improved_count,
    "rejected_count": rejected_count,
    "trials_tested": trials_per_cycle,
    "sample_trials": sample_trials[-5:],
    "note": summary,
    "next_goal": next_goal,
    "weights": brain["weights"]
})

logs = logs[:100]
with open(LOGS_FILE, "w") as f:
    json.dump(logs, f, indent=2)

print(f"Gen {current_gen} | {status} | {mode} | Score: {brain['best_score']}%")
