import csv
import os
import time

import numpy

from database import (load_all_actor_encodings, get_actor_details,
                      get_filmography, search_actors_by_name)
from recognition import preprocess_image, detect_face_locations, MATCH_THRESHOLD
from threshold_test import closest_actor, tidy

IMAGE_TYPES = (".jpg", ".jpeg", ".png", ".bmp")
rows = []


def images_in(folder):
    return sorted(f for f in os.listdir(folder) if f.lower().endswith(IMAGE_TYPES))


def accuracy(actors):
    print(f"\n1. ACCURACY (threshold {MATCH_THRESHOLD})")
    correct = total = 0
    for f in images_in("test_images/known"):
        name, dist = closest_actor(os.path.join("test_images/known", f), actors)
        total += 1
        if name is None:
            result = "No usable face"
        elif dist > MATCH_THRESHOLD:
            result = "Rejected (no match)"
        elif tidy(f) == tidy(name):
            result, correct = "Correct", correct + 1
        else:
            result = "Wrong actor"
        d = "-" if dist is None else f"{dist:.3f}"
        print(f"  {f:28} {str(name):20} {d:>6}  {result}")
        rows.append(["accuracy", f, name, d, result])
    print(f"  Correct: {correct}/{total}")
    rows.append(["accuracy_total", "", "", "", f"{correct}/{total}"])


def detection():
    print("\n2. FACE DETECTION (actor_images)")
    found = total = 0
    for f in images_in("actor_images"):
        image, err = preprocess_image(os.path.join("actor_images", f))
        faces, err2 = (None, err) if err else detect_face_locations(image)
        total += 1
        ok = not err2 and faces
        found += 1 if ok else 0
        result = "Face detected" if ok else f"Failed ({err2})"
        print(f"  {f:34} {result}")
        rows.append(["detection", f, "", "", result])
    print(f"  Detected: {found}/{total}")
    rows.append(["detection_total", "", "", "", f"{found}/{total}"])


def query_speed(actors):
    print("\n3. QUERY SPEED")
    ids = [a["id"] for a in actors]
    queries = {
        "actor details": lambda i: get_actor_details(i),
        "filmography": lambda i: get_filmography(i),
        "name search": lambda i: search_actors_by_name("a"),
    }
    all_times = []
    for label, fn in queries.items():
        times = []
        for _ in range(5):
            for i in ids:
                start = time.perf_counter()
                fn(i)
                times.append(time.perf_counter() - start)
        avg = sum(times) / len(times)
        all_times += times
        print(f"  {label:14} runs {len(times):3}  average {avg:.4f} s  max {max(times):.4f} s")
        rows.append(["speed", label, len(times), f"{avg:.4f}", f"{max(times):.4f}"])
    overall = sum(all_times) / len(all_times)
    print(f"  Overall average: {overall:.4f} s")
    rows.append(["speed_total", "", len(all_times), f"{overall:.4f}", ""])


if __name__ == "__main__":
    actors = load_all_actor_encodings()
    accuracy(actors)
    detection()
    query_speed(actors)
    with open("evidence_results.csv", "w", newline="") as fh:
        csv.writer(fh).writerows([["test", "item", "detail", "value", "result"]] + rows)
    print("\nSaved evidence_results.csv")
