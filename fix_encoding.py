"""Regenerate the face encoding for one actor whose record was stored as text."""
import shutil
import sqlite3

import face_recognition

ACTOR_ID = 20
IMAGE_PATH = "actor_images/Dwayne_Johnson.jpg"  # change if the file is named differently

image = face_recognition.load_image_file(IMAGE_PATH)
encodings = face_recognition.face_encodings(image)

if len(encodings) != 1:
    print(f"Expected one face, found {len(encodings)}. Nothing was changed.")
else:
    shutil.copy("actors.db", "actors_backup.db")
    conn = sqlite3.connect("actors.db")
    old = conn.execute("SELECT face_encoding FROM actors WHERE actor_id = ?",
                       (ACTOR_ID,)).fetchone()[0]
    print("Old value (first 60 characters):", repr(old[:60]))
    conn.execute("UPDATE actors SET face_encoding = ? WHERE actor_id = ?",
                 (encodings[0].tobytes(), ACTOR_ID))
    conn.commit()
    new_type = conn.execute("SELECT typeof(face_encoding) FROM actors WHERE actor_id = ?",
                            (ACTOR_ID,)).fetchone()[0]
    conn.close()
    print("Updated. Stored type is now:", new_type)
