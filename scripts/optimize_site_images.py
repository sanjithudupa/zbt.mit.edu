"""Generate display images; preserve original Gallery and Brothers modal photos."""
import hashlib
import json
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "public"
IMAGES = PUBLIC / "images"
OUTPUT = IMAGES / "optimized"
CACHE = ROOT / "scripts/.site-image-cache.json"
MANIFEST = ROOT / "src/data/siteImages.generated.json"
GROUPS = {"hero":1600,"brothers":960,"home":800,"rush":800,"events":800,"house":1200,"alumni":800}
try:
    cache = json.loads(CACHE.read_text())
except (OSError, ValueError):
    cache = {}
new_cache, manifest, written = {}, {}, set()

def make(source, target, max_edge, lossless=False):
    key = hashlib.sha256(source.read_bytes() + f"|{max_edge}|80|{lossless}|v1".encode()).hexdigest()
    relative = target.relative_to(PUBLIC).as_posix()
    written.add(target)
    new_cache[relative] = key
    if cache.get(relative) == key and target.is_file():
        return "/" + relative
    with Image.open(source) as original:
        im = ImageOps.exif_transpose(original)
        im = im.convert("RGBA" if "A" in im.getbands() or "transparency" in im.info else "RGB")
        im.thumbnail((max_edge, max_edge), Image.Resampling.LANCZOS)
        target.parent.mkdir(parents=True, exist_ok=True)
        im.save(target, "WEBP", quality=80, method=6, lossless=lossless)
    return "/" + relative

for group, size in GROUPS.items():
    for source in sorted((IMAGES / group).rglob("*")):
        if not source.is_file() or source.suffix.lower() not in {".jpeg", ".jpg", ".png", ".webp"}:
            continue
        target = OUTPUT / source.relative_to(IMAGES).parent / (source.name + ".webp")
        manifest["/" + source.relative_to(PUBLIC).as_posix()] = make(source, target, size)
crest = PUBLIC / "zbt_crest.png"
if crest.is_file():
    manifest["/zbt_crest.png"] = make(crest, OUTPUT / "crest-128.webp", 128, lossless=True)
    manifest["/zbt_crest@2x.png"] = make(crest, OUTPUT / "crest-256.webp", 256, lossless=True)
# Remove only stale generated WebPs, never originals.
for path in OUTPUT.rglob("*.webp"):
    if path not in written:
        path.unlink()
OUTPUT.mkdir(parents=True, exist_ok=True)
CACHE.write_text(json.dumps(new_cache, sort_keys=True))
MANIFEST.write_text(json.dumps(manifest, sort_keys=True, indent=2) + "\n")
print(f"Optimized {len(manifest)} image variants")
