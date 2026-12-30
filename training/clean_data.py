"""Clean a YOLO dataset: drop broken and duplicate images and bad labels."""
import hashlib, sys
from pathlib import Path
from PIL import Image

def valid_line(line: str, n_classes: int) -> bool:
    p = line.split()
    if len(p) != 5 or not p[0].isdigit() or int(p[0]) >= n_classes:
        return False
    try:
        return all(0 <= float(v) <= 1 for v in p[1:])
    except ValueError:
        return False

def clean(root: Path, n_classes: int) -> None:
    seen: set[str] = set()  # hash set: O(1) duplicate lookup
    removed = 0
    for img in sorted((root / "images").rglob("*.jpg")):
        label = root / "labels" / img.relative_to(root / "images").with_suffix(".txt")
        digest = hashlib.md5(img.read_bytes()).hexdigest()
        try:
            with Image.open(img) as im:
                im.verify()
            ok = digest not in seen
        except Exception:
            ok = False
        if not ok:
            img.unlink()
            label.unlink(missing_ok=True)
            removed += 1
            continue
        seen.add(digest)
        if label.exists():
            good = [l for l in label.read_text().splitlines() if valid_line(l, n_classes)]
            label.write_text("\n".join(good))
    print(f"kept={len(seen)} removed={removed}")

if __name__ == "__main__":
    clean(Path(sys.argv[1]), int(sys.argv[2]))
