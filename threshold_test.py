"""Compare matching thresholds using a folder of test photos.

Folder layout (next to app.py):
    test_images/known/    actors in the database, e.g. Tom_Holland.jpg, Zendaya_2.jpg
    test_images/unknown/  people who are NOT in the database, any file name
"""
import csv
import os
import re

import numpy

from database import load_all_actor_encodings
from recognition import (preprocess_image, detect_face_locations,
                         extract_face_encoding)

THRESHOLDS = [0.45, 0.50, 0.55, 0.60, 0.65, 0.70]
IMAGE_TYPES = (".jpg", ".jpeg", ".png", ".bmp")


def tidy(name):
    """'Tom_Holland_2.jpg' and 'Tom Holland' both become 'tom holland'."""
    name = os.path.splitext(name)[0]
    name = re.sub(r"[_ ]\d+$", "", name)  # drop a trailing photo number
    return name.replace("_", " ").replace(".", "").strip().lower()


def closest_actor(path, actors):
    """Return (actor name, distance), or (None, None) if no face is usable."""
    image, error = preprocess_image(path)
    if error:
        return None, None
    faces, error = detect_face_locations(image)
    if error:
        return None, None
    encoding, error = extract_face_encoding(image, faces)
    if error:
        return None, None
    distances = [numpy.linalg.norm(encoding - a["encoding"]) for a in actors]
    best = int(numpy.argmin(distances))
    return actors[best]["name"], float(distances[best])


def classify(group, filename, name, distance, threshold):
    """Decide what the system would have done at this threshold."""
    accepted = distance <= threshold
    if group == "unknown":
        return "Stranger accepted" if accepted else "Stranger rejected"
    if not accepted:
        return "Known actor missed"
    return "Correct actor" if tidy(filename) == tidy(name) else "Wrong actor"


def main():
    actors = load_all_actor_encodings()
    if not actors:
        print("No actors in the database. Run your database setup first.")
        return

    results = []
    for group in ("known", "unknown"):
        folder = os.path.join("test_images", group)
        for filename in sorted(os.listdir(folder)):
            if not filename.lower().endswith(IMAGE_TYPES):
                continue
            name, distance = closest_actor(os.path.join(folder, filename), actors)
            if name is None:
                print(f"No usable face, left out: {filename}")
                continue
            results.append((group, filename, name, distance))

    with open("threshold_results.csv", "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Group", "Photo", "Closest actor", "Distance"])
        for group, filename, name, distance in results:
            writer.writerow([group, filename, name, round(distance, 3)])
            print(f"{group:8} {filename:30} {name:22} {distance:.3f}")

    columns = ["Correct actor", "Wrong actor", "Known actor missed",
               "Stranger accepted", "Stranger rejected"]
    print("\nThreshold | " + " | ".join(columns) + " | Overall correct")
    for threshold in THRESHOLDS:
        outcomes = [classify(g, f, n, d, threshold) for g, f, n, d in results]
        counts = [outcomes.count(c) for c in columns]
        right = outcomes.count("Correct actor") + outcomes.count("Stranger rejected")
        cells = " | ".join(f"{c:^{len(h)}}" for c, h in zip(counts, columns))
        print(f"{threshold:^9.2f} | {cells} | {right}/{len(results)}")


if __name__ == "__main__":
    main()
