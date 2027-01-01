"""
Rename dataset images descriptively and rewrite labels.csv with verified labels,
lighting conditions, observations, and a clean tune/test/exclude split.

Usage:
  1. Dry run (preview only):
     python update_dataset.py --img-dir data --csv data/labels.csv
  2. Apply changes:
     python update_dataset.py --img-dir data --csv data/labels.csv --apply
"""

import argparse
import csv
import os
import shutil
import subprocess
from pathlib import Path

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".bmp"}

DATASET_RECORDS = [
    {
        "old_image": "PXL_20261231_132813381.jpg",
        "image": "yonex_plain_wall_ambient.jpg",
        "object": "yonex_cover",
        "condition": "plain wall ambient",
        "expected_response": "Black with white and grey accents.",
        "accepted_colors": "black|charcoal|white|grey",
        "split": "tune",
        "observations": "Small foreground (~20% area) on white door; ambient indoor light; tests white background leakage.",
    },
    {
        "old_image": "PXL_20261231_132827325.jpg",
        "image": "yonex_plain_wall_flash.jpg",
        "object": "yonex_cover",
        "condition": "plain wall flash",
        "expected_response": "Black with white and grey accents.",
        "accepted_colors": "black|charcoal|dark grey|white",
        "split": "test",
        "observations": "Direct flash creates glossy sheen on black nylon pushing highlights toward dark grey/silver.",
    },
    {
        "old_image": "PXL_20261231_132827325~2.jpg",
        "image": "yonex_plain_wall_flash_cropped.jpg",
        "object": "yonex_cover",
        "condition": "plain wall flash cropped",
        "expected_response": "Black with white and grey accents.",
        "accepted_colors": "black|charcoal|dark grey|white",
        "split": "exclude",
        "observations": "Manually cropped duplicate of yonex_plain_wall_flash; excluded so manual cropping does not inflate ROI metrics.",
    },
    {
        "old_image": "PXL_20261231_132850908.jpg",
        "image": "lining_plain_wall_flash.jpg",
        "object": "lining_cover",
        "condition": "plain wall flash",
        "expected_response": "Dark red.",
        "accepted_colors": "red|dark red|maroon",
        "split": "test",
        "observations": "Flash shot against white door; deep crimson/dark red with thin black trim (~18% of frame).",
    },
    {
        "old_image": "PXL_20261231_132916956.jpg",
        "image": "lining_plain_wall_ambient_01.jpg",
        "object": "lining_cover",
        "condition": "plain wall ambient",
        "expected_response": "Red.",
        "accepted_colors": "red|dark red|maroon",
        "split": "tune",
        "observations": "Ambient indoor light on white door; small foreground (~18% of frame); background-leakage test.",
    },
    {
        "old_image": "PXL_20261231_132935212.jpg",
        "image": "lining_plain_wall_ambient_02.jpg",
        "object": "lining_cover",
        "condition": "plain wall ambient",
        "expected_response": "Red.",
        "accepted_colors": "red|dark red|maroon",
        "split": "tune",
        "observations": "Second ambient shot on white door (similar framing to ambient_01, slightly brighter top light).",
    },
    {
        "old_image": "PXL_20261231_132935212~2.jpg",
        "image": "lining_plain_wall_ambient_cropped.jpg",
        "object": "lining_cover",
        "condition": "plain wall ambient cropped",
        "expected_response": "Red.",
        "accepted_colors": "red|dark red|maroon",
        "split": "exclude",
        "observations": "Manually cropped duplicate of lining_plain_wall_ambient_02; excluded from primary accuracy metrics.",
    },
    {
        "old_image": "PXL_20261231_140413211.jpg",
        "image": "navypolo_cluttered_desk.jpg",
        "object": "navy_polo",
        "condition": "cluttered desk",
        "expected_response": "Navy blue.",
        "accepted_colors": "navy blue|dark blue|navy",
        "split": "tune",
        "observations": "Laid flat on brown desk with laptop, mouse, headphones, and brown chair visible; overhead light slightly washes navy.",
    },
    {
        "old_image": "PXL_20261231_140958411.jpg",
        "image": "outfit_white_shirt_black_pants.jpg",
        "object": "white_shirt_black_pants",
        "condition": "two objects wood bg",
        "expected_response": "White and black.",
        "accepted_colors": "white|black",
        "split": "tune",
        "observations": "Open white shirt with black trousers hanging dead-center over light wood wardrobe; narrow center crop sees mostly black.",
    },
    {
        "old_image": "PXL_20261231_141136003.jpg",
        "image": "navypolo_wood_ambient.jpg",
        "object": "navy_polo",
        "condition": "wood background ambient",
        "expected_response": "Navy blue.",
        "accepted_colors": "navy blue|dark blue|navy|blue",
        "split": "tune",
        "observations": "Hanging on light wooden wardrobe in even indoor light; cleanest navy reference shot.",
    },
    {
        "old_image": "PXL_20261231_141318637.jpg",
        "image": "navypolo_wood_harsh_light.jpg",
        "object": "navy_polo",
        "condition": "wood background harsh light",
        "expected_response": "Dark navy blue.",
        "accepted_colors": "navy blue|dark blue|navy",
        "split": "test",
        "observations": "Strong directional glare on upper-right sleeve and wardrobe while lower-left fabric falls into near-black shadow.",
    },
    {
        "old_image": "PXL_20261231_141617394.jpg",
        "image": "navypolo_hand_held_white_bg.jpg",
        "object": "navy_polo",
        "condition": "hand-held white bg",
        "expected_response": "Very dark blue, almost black.",
        "accepted_colors": "navy blue|dark blue|navy|black",
        "split": "tune",
        "observations": "Classic navy-vs-black trap: white door meters exposure down so polo reads nearly black; hand/grey sleeve at top.",
    },
    {
        "old_image": "PXL_20261231_141904553.jpg",
        "image": "mauvetee_hand_held_ambient.jpg",
        "object": "mauve_tee",
        "condition": "hand-held ambient",
        "expected_response": "Muted purple with an off-white print.",
        "accepted_colors": "purple|mauve|dusty pink|pink|white|cream",
        "split": "tune",
        "observations": "Large off-white square chest graphic sits dead-center; small center ROI mistakenly reads white instead of dusty purple.",
    },
    {
        "old_image": "PXL_20261231_141918182.jpg",
        "image": "mauvetee_hand_held_flash.jpg",
        "object": "mauve_tee",
        "condition": "hand-held flash",
        "expected_response": "Muted purple with an off-white print.",
        "accepted_colors": "purple|mauve|dusty pink|pink|white|cream",
        "split": "test",
        "observations": "Flash shot against white door with hard shadow on left; same central cream graphic trap.",
    },
    {
        "old_image": "PXL_20261231_142012732.jpg",
        "image": "greencloth_hand_held_ambient.jpg",
        "object": "green_cloth",
        "condition": "hand-held ambient",
        "expected_response": "Muted green and white.",
        "accepted_colors": "green|light green|sage green|grey-green|white",
        "split": "tune",
        "observations": "Fine green-and-white waffle weave blends into muted sage/greyish-green when downscaled; hand visible top-left.",
    },
    {
        "old_image": "PXL_20261231_142023180.jpg",
        "image": "greencloth_hand_held_dim.jpg",
        "object": "green_cloth",
        "condition": "hand-held dim",
        "expected_response": "Muted green and white.",
        "accepted_colors": "green|light green|sage green|grey-green|teal",
        "split": "test",
        "observations": "Dimmer cooler shot with shadow on left; low saturation pushes fabric close to greenish-grey.",
    },
    {
        "old_image": "PXL_20261231_142240495.jpg",
        "image": "suitcase_indoor_ambient.jpg",
        "object": "maroon_suitcase",
        "condition": "indoor ambient",
        "expected_response": "Maroon.",
        "accepted_colors": "maroon|burgundy|dark red|purple",
        "split": "tune",
        "observations": "Textured dark maroon/wine suitcase on grey floor before wood cabinet; yellow warranty sticker upper-left.",
    },
    {
        "old_image": "PXL_20261231_142257506.jpg",
        "image": "suitcase_indoor_flash.jpg",
        "object": "maroon_suitcase",
        "condition": "indoor flash",
        "expected_response": "Maroon.",
        "accepted_colors": "maroon|burgundy|dark red|purple",
        "split": "test",
        "observations": "Flash creates white specular glare along top-right curved edge and shifts maroon slightly brighter.",
    },
    {
        "old_image": "PXL_20261231_143024909.jpg",
        "image": "yellowbag_hand_held_ambient_01.jpg",
        "object": "yellow_bag",
        "condition": "hand-held ambient",
        "expected_response": "Bright yellow.",
        "accepted_colors": "yellow",
        "split": "tune",
        "observations": "Bright yellow plastic carry bag held diagonally against white door; tiny silver prints; grey sleeve top-left.",
    },
    {
        "old_image": "PXL_20261231_143034172.jpg",
        "image": "yellowbag_hand_held_ambient_02.jpg",
        "object": "yellow_bag",
        "condition": "hand-held ambient",
        "expected_response": "Bright yellow.",
        "accepted_colors": "yellow",
        "split": "tune",
        "observations": "Second ambient angle with slight glossy reflection along plastic creases.",
    },
    {
        "old_image": "PXL_20261231_143039238.jpg",
        "image": "yellowbag_hand_held_flash.jpg",
        "object": "yellow_bag",
        "condition": "hand-held flash",
        "expected_response": "Yellow.",
        "accepted_colors": "yellow|mustard",
        "split": "test",
        "observations": "Flash shot in dimmer room casting heavy dark shadow behind bag; lower portion shifts slightly warmer/mustard.",
    },
    {
        "old_image": "PXL_20261231_143129541.jpg",
        "image": "stripetee_hand_held_ambient.jpg",
        "object": "stripe_tee",
        "condition": "hand-held ambient",
        "expected_response": "Two colors, dark red and off-white.",
        "accepted_colors": "red|dark red|maroon|white|cream|off-white",
        "split": "tune",
        "observations": "Bold horizontal brick-red/maroon and cream stripes held against white door; clean two-color test.",
    },
    {
        "old_image": "PXL_20261231_143135571.jpg",
        "image": "stripetee_hand_held_flash.jpg",
        "object": "stripe_tee",
        "condition": "hand-held flash",
        "expected_response": "Two colors, dark red and off-white.",
        "accepted_colors": "red|dark red|maroon|white|cream|off-white",
        "split": "test",
        "observations": "Flash shot with hard left shadow; higher contrast between dark red and cream stripes.",
    },
    {
        "old_image": "PXL_20261231_143356526.jpg",
        "image": "beigetee_hand_held_ambient.jpg",
        "object": "beige_tee",
        "condition": "hand-held ambient",
        "expected_response": "Beige.",
        "accepted_colors": "beige|tan|light brown|dusty pink|pink",
        "split": "tune",
        "observations": "Warm dusty beige/tan with subtle blush-pink undertone against white door; proves skin-masking is risky.",
    },
    {
        "old_image": "PXL_20261231_143401637.jpg",
        "image": "beigetee_hand_held_dim_flash.jpg",
        "object": "beige_tee",
        "condition": "hand-held dim flash",
        "expected_response": "Beige.",
        "accepted_colors": "beige|tan|light brown|dusty pink|pink",
        "split": "tune",
        "observations": "Dimmer room with flash casting dark shadow bottom-left; slightly deeper taupe/beige tone.",
    },
    {
        "old_image": "PXL_20261231_143418940.jpg",
        "image": "beigetee_wood_ambient.jpg",
        "object": "beige_tee",
        "condition": "wood background ambient",
        "expected_response": "Light beige.",
        "accepted_colors": "beige|off-white|cream|light grey|pink",
        "split": "test",
        "observations": "Hard low-contrast case: pale beige shirt blends with tan wood wardrobe and shifts cooler/paler under overhead light.",
    },
    {
        "old_image": "PXL_20261231_143544549.jpg",
        "image": "plaid_hand_held_ambient.jpg",
        "object": "plaid_shirt",
        "condition": "hand-held ambient",
        "expected_response": "Patterned, black, grey, and white.",
        "accepted_colors": "black|grey|white",
        "split": "tune",
        "observations": "Black, grey, and white plaid shirt against white door; tiny bright blue collar tag should be ignored as noise.",
    },
    {
        "old_image": "PXL_20261231_143549207.jpg",
        "image": "plaid_hand_held_flash.jpg",
        "object": "plaid_shirt",
        "condition": "hand-held flash",
        "expected_response": "Patterned, black, grey, and white.",
        "accepted_colors": "black|grey|white",
        "split": "tune",
        "observations": "Flash shot with slight focus softness and hard shadow on left.",
    },
    {
        "old_image": "PXL_20261231_143558866.jpg",
        "image": "plaid_wood_ambient.jpg",
        "object": "plaid_shirt",
        "condition": "wood background ambient",
        "expected_response": "Patterned, black, grey, and white.",
        "accepted_colors": "black|grey|white",
        "split": "tune",
        "observations": "Hanging on light wood wardrobe in bright indoor light; white squares carry a slight cool bluish tint.",
    },
    {
        "old_image": "PXL_20261231_143614205.jpg",
        "image": "plaid_wood_dim.jpg",
        "object": "plaid_shirt",
        "condition": "wood background dim",
        "expected_response": "Patterned, black, grey, and white.",
        "accepted_colors": "black|grey|white",
        "split": "test",
        "observations": "Dimmer, grainier shot on wood wardrobe with noticeable cool blue-grey cast and green cloth edge top-left.",
    },
]

CSV_FIELDS = [
    "image",
    "object",
    "condition",
    "expected_response",
    "accepted_colors",
    "split",
    "observations",
]


def is_git_tracked(path: Path) -> bool:
    res = subprocess.run(
        ["git", "ls-files", "--error-unmatch", str(path)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return res.returncode == 0


def move_file(src: Path, dst: Path) -> None:
    if is_git_tracked(src):
        subprocess.run(["git", "mv", str(src), str(dst)], check=True)
    else:
        src.rename(dst)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--img-dir", required=True, help="Folder containing the PXL_*.jpg images")
    parser.add_argument("--csv", required=True, help="Path to labels.csv")
    parser.add_argument("--apply", action="store_true", help="Apply renames and overwrite labels.csv")
    args = parser.parse_args()

    img_dir = Path(args.img_dir)
    csv_path = Path(args.csv)

    if not img_dir.is_dir():
        raise SystemExit(f"Image directory not found: {img_dir}")

    mapped_old = {r["old_image"] for r in DATASET_RECORDS}
    mapped_new = {r["image"] for r in DATASET_RECORDS}

    # Warn about any extra unmapped image files (e.g., a 31st image)
    extras = sorted(
        p.name for p in img_dir.iterdir()
        if p.is_file() and p.suffix.lower() in IMAGE_EXTS
        and p.name not in mapped_old and p.name not in mapped_new
    )
    if extras:
        print(f"[WARNING] Found {len(extras)} unmapped image(s) in {img_dir}:")
        for name in extras:
            print(f"  - {name}")
        print()

    renamed_count = 0
    already_done = 0
    missing = []

    for rec in DATASET_RECORDS:
        old_path = img_dir / rec["old_image"]
        new_path = img_dir / rec["image"]

        if new_path.exists() and not old_path.exists():
            print(f"[ALREADY RENAMED] {rec['image']}")
            already_done += 1
            continue

        if not old_path.exists():
            print(f"[MISSING] {old_path}")
            missing.append(rec["old_image"])
            continue

        print(f"{rec['old_image']}  -->  {rec['image']}  [{rec['split']}]")
        if args.apply:
            move_file(old_path, new_path)
            renamed_count += 1

    print(
        f"\nSummary: {len(DATASET_RECORDS)} total | "
        f"{renamed_count if args.apply else len(DATASET_RECORDS) - already_done - len(missing)} to rename | "
        f"{already_done} already renamed | {len(missing)} missing"
    )

    if not args.apply:
        print("Dry run complete. Re-run with --apply to rename files and write labels.csv.")
        return

    if csv_path.exists():
        backup_path = csv_path.with_name(csv_path.stem + "_backup.csv")
        shutil.copy2(csv_path, backup_path)
        print(f"Backed up existing CSV to: {backup_path}")

    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        writer.writeheader()
        for rec in DATASET_RECORDS:
            writer.writerow({k: rec[k] for k in CSV_FIELDS})

    print(f"Wrote updated {csv_path} (18 tune, 10 test, 2 exclude).")


if __name__ == "__main__":
    main()