"""Re-import the 12 biology images from temp_images/ back into the database."""
import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "biology.db")
TEMP_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "temp_images")

# Original drive IDs from previous session
IMAGES = [
    (1, "IMG_20260408_110521.jpg", "1LJAk4XaThzx688WrMaof88ebH5UX8VFf"),
    (2, "IMG_20260408_110517.jpg", "1Vw3AnCsnunSY54Dt1FgNN82ONFaC4XJu"),
    (3, "IMG_20260408_110513.jpg", "1aAKOgup6mTpksrFxWxEg_bpK5C6Z7K8W"),
    (4, "IMG_20260408_110502.jpg", "1odFywQFx-qgwmAa0Hd70COj8jiZGMJ_e"),
    (5, "IMG_20260408_110455.jpg", "1XNPvDHfF-jh5kZWtgnmTB7IyfPolbyCR"),
    (6, "IMG_20260408_110444.jpg", "1FtXq791pLHUQGTfHaOblUeanSD8SaF10"),
    (7, "IMG_20260408_110438.jpg", "1Ky2qmKEFRGWmTgsuyzillZ99YrskuyKh"),
    (8, "IMG_20260408_110433.jpg", "1pb4Y5Y40XAtDUX68RUfF2_VMgb24mRAB"),
    (9, "IMG_20260408_110426.jpg", "181SXPut8_1Sf4ANEbcHYprG3Oi-r9unF"),
    (10, "IMG_20260408_110421.jpg", "13P9Di7MzSV3UJ1R8qcoYjGTon7_dJr5l"),
    (11, "IMG_20260408_110410.jpg", "11HoC-vMKwWk09fUgvkcWlRzYtucAUxIH"),
    (12, "IMG_20260408_110404.jpg", "1HCyqEEsSZAJpk70tQdVyPPOKreeo_inL"),
]

def reimport():
    db = sqlite3.connect(DB_PATH)
    count = 0
    for idx, name, drive_id in IMAGES:
        # Find the temp file (may have prefix like "1_IMG...")
        temp_path = os.path.join(TEMP_DIR, f"{idx}_{name}")
        if not os.path.exists(temp_path):
            print(f"WARN: {temp_path} not found")
            continue
        with open(temp_path, "rb") as f:
            image_data = f.read()
        db.execute(
            "INSERT OR REPLACE INTO images (id, drive_id, name, mime_type, image_data, image_text, description) VALUES (?,?,?,?,?,?,?)",
            (idx, drive_id, name, "image/jpeg", image_data, "", "")
        )
        count += 1
        print(f"Imported: {name} (id={idx}, {len(image_data)} bytes)")
    db.commit()
    db.close()
    print(f"\nDone: {count} images imported.")

if __name__ == "__main__":
    reimport()
