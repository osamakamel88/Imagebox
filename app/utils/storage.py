import os
import json
import time
from datetime import datetime
from PIL import Image
import io

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GALLERY_DIR = os.path.join(ROOT_DIR, "storage", "outputs")
METADATA_FILE = os.path.join(GALLERY_DIR, "history.json")

def init_storage():
    os.makedirs(GALLERY_DIR, exist_ok=True)
    if not os.path.exists(METADATA_FILE):
        with open(METADATA_FILE, "w", encoding="utf-8") as f:
            json.dump([], f)

def save_image_to_gallery(image_bytes: bytes, prompt: str, provider: str, model: str, aspect_ratio: str = "1:1", extra_meta: dict = None) -> str:
    init_storage()
    timestamp = int(time.time())
    date_str = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"imagebox_{date_str}_{timestamp}.png"
    filepath = os.path.join(GALLERY_DIR, filename)

    # Save image file
    img = Image.open(io.BytesIO(image_bytes))
    img.save(filepath, "PNG")

    # Record metadata
    meta = {
        "filename": filename,
        "filepath": filepath,
        "prompt": prompt,
        "provider": provider,
        "model": model,
        "aspect_ratio": aspect_ratio,
        "width": img.width,
        "height": img.height,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "timestamp": timestamp,
    }
    if extra_meta:
        meta.update(extra_meta)

    history = get_gallery_history()
    history.insert(0, meta)
    # Keep last 500 items
    history = history[:500]

    with open(METADATA_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2, ensure_ascii=False)

    return filepath

def get_gallery_history() -> list:
    init_storage()
    try:
        if os.path.exists(METADATA_FILE):
            with open(METADATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        pass
    return []

def delete_gallery_item(filename: str):
    init_storage()
    history = get_gallery_history()
    updated = [item for item in history if item.get("filename") != filename]
    
    filepath = os.path.join(GALLERY_DIR, filename)
    if os.path.exists(filepath):
        try:
            os.remove(filepath)
        except Exception:
            pass

    with open(METADATA_FILE, "w", encoding="utf-8") as f:
        json.dump(updated, f, indent=2, ensure_ascii=False)
