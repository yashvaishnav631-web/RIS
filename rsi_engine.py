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

def predict_with_weights(x, weights):
    w0, w1, w2, w3 = weights
    return w0 * math.sin(x) + w1 * (x ** 2) + w2 * x + w3

def evaluate_weights(weights):
    total_error = 0.0
    for i in range(1, 51):
        x = i / 10.0
        target = target_formula(x)
        pred = predict_with_weights(x, weights)
        total_error += abs(target - pred)
    avg_error = total_error / 50.0
    score = max(0.0, 100.0 - (avg_error * 2))
    return round(score, 4), round(avg_error, 4)

try:
    with open(BRAIN_FILE, "r") as f:
        brain = json.load(f)
except FileNotFoundError:
    brain = {
        "generation": 0,
        "weights": [0.0, 0.0, 0.0, 0.0],
        "best_score": 0.0,
        "best_error": 999.0
    }

current_gen = brain["generation"] + 1
best_weights = brain["weights"]
best_score, best_error = evaluate_weights(best_weights)

promoted = False
best_candidate_weights = best_weights
best_candidate_score = best_score
best_candidate_error = best_error
mutation_strength = 0.5 if best_score < 80 else (0.1 if best_score < 95 else 0.02)

# Detailed background activity tracking
improved_count = 0
rejected_count = 0
sample_trials = []

for trial in range(1, 101):
    candidate = [w + random.uniform(-mutation_strength, mutation_strength) for w in best_weights]
    score, err = evaluate_weights(candidate)
    
    if trial <= 3 or score > best_candidate_score:
        sample_trials.append({
            "trial": trial,
            "score": score,
            "error": err,
            "result": "BEAT_BEST" if score > best_candidate_score else "REJECTED"
        })
        
    if score > best_candidate_score:
        best_candidate_score = score
        best_candidate_error = err
        best_candidate_weights = candidate
        promoted = True
        improved_count += 1
    else:
        rejected_count += 1

old_score = best_score
if promoted:
    brain["weights"] = [round(w, 5) for w in best_candidate_weights]
    brain["best_score"] = best_candidate_score
    brain["best_error"] = best_candidate_error
    status = "PROMOTED"
    change_note = f"Accuracy {old_score}% se {best_candidate_score}% hui. {improved_count} baar behtar version mila, {rejected_count} reject kiye gaye."
else:
    status = "KEPT_BEST"
    change_note = f"100 mutations test kiye, par purana version ({old_score}%) hi sabse best raha."

brain["generation"] = current_gen
with open(BRAIN_FILE, "w") as f:
    json.dump(brain, f, indent=2)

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
    "mutation_strength": mutation_strength,
    "improved_count": improved_count,
    "rejected_count": rejected_count,
    "trials_tested": 100,
    "sample_trials": sample_trials[-5:],
    "note": change_note,
    "weights": brain["weights"]
})

logs = logs[:100]
with open(LOGS_FILE, "w") as f:
    json.dump(logs, f, indent=2)

print(f"Gen {current_gen} complete | Status: {status} | Score: {brain['best_score']}%")
