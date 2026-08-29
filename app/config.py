import os
import toml

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_PATH = os.path.join(ROOT_DIR, "config.toml")
EXAMPLE_CONFIG_PATH = os.path.join(ROOT_DIR, "config.example.toml")

DEFAULT_CONFIG = {
    "app": {
        "default_provider": "pollinations",
        "default_aspect_ratio": "1:1",
        "default_style": "cinematic",
        "save_history": True,
        "gallery_dir": os.path.join(ROOT_DIR, "storage", "outputs"),
    },
    "providers": {
        "pollinations": {
            "model": "flux",
            "enhance_prompt": False,
        },
        "huggingface": {
            "api_key": "",
            "model": "black-forest-labs/FLUX.1-schnell",
        },
        "openai": {
            "api_key": "",
            "model": "dall-e-3",
            "quality": "standard",
        },
        "stability": {
            "api_key": "",
            "model": "sd3.5-large",
        },
        "together": {
            "api_key": "",
            "model": "black-forest-labs/FLUX.1-schnell-Free",
        },
        "fal": {
            "api_key": "",
            "model": "fal-ai/flux/schnell",
        }
    }
}

def load_config() -> dict:
    if not os.path.exists(CONFIG_PATH):
        save_config(DEFAULT_CONFIG)
        return DEFAULT_CONFIG.copy()
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            user_config = toml.load(f)
            # Merge with defaults
            merged = DEFAULT_CONFIG.copy()
            for key, val in user_config.items():
                if isinstance(val, dict) and key in merged:
                    merged[key].update(val)
                else:
                    merged[key] = val
            return merged
    except Exception:
        return DEFAULT_CONFIG.copy()

def save_config(cfg: dict):
    os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        toml.dump(cfg, f)

def get_config():
    return load_config()
