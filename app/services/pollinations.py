import urllib.parse
import random
import requests
import base64
from io import BytesIO
from PIL import Image

POLLINATIONS_IMAGE_URL = "https://image.pollinations.ai/prompt/"

ASPECT_RATIOS = {
    "1:1 (Square)": (1024, 1024),
    "16:9 (Landscape / YouTube)": (1280, 720),
    "9:16 (Portrait / Reels & TikTok)": (720, 1280),
    "4:5 (Instagram Portrait)": (896, 1120),
    "3:2 (Classic Photo)": (1152, 768),
    "2:3 (Tall Photo)": (768, 1152),
}

MODELS = {
    "FLUX (Best Quality & Realism)": "flux",
    "FLUX Realism (Photorealistic)": "flux-realism",
    "FLUX Anime (Japanese Animation)": "flux-anime",
    "FLUX 3D (3D Pixar / CGI Render)": "flux-3d",
    "FLUX Cablys (Artistic & Conceptual)": "flux-cablys",
    "Turbo (Fastest Generation)": "turbo",
}

def generate_image_pollinations(
    prompt: str,
    aspect_ratio: str = "1:1 (Square)",
    model_name: str = "flux",
    seed: int = -1,
    negative_prompt: str = "",
    enhance: bool = False,
    timeout: int = 60,
) -> tuple[bytes, str]:
    """
    Generates an image via Pollinations AI (100% Free, No API key needed).
    Returns (image_bytes, final_url).
    """
    width, height = ASPECT_RATIOS.get(aspect_ratio, (1024, 1024))
    if seed <= 0:
        seed = random.randint(1, 999999999)

    final_prompt = prompt
    if negative_prompt:
        final_prompt = f"{prompt} [avoid: {negative_prompt}]"

    encoded_prompt = urllib.parse.quote(final_prompt)
    
    # Construct URL parameters
    params = {
        "width": width,
        "height": height,
        "model": model_name,
        "seed": seed,
        "nologo": "true",
        "nofeed": "true",
        "enhance": "true" if enhance else "false",
    }
    
    query_str = urllib.parse.urlencode(params)
    url = f"{POLLINATIONS_IMAGE_URL}{encoded_prompt}?{query_str}"

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8"
    }

    response = requests.get(url, headers=headers, timeout=timeout, verify=False)
    if response.status_code == 200 and len(response.content) > 1000:
        return response.content, url
    else:
        raise Exception(f"Pollinations AI returned HTTP {response.status_code}: {response.text[:200]}")

def alter_image_pollinations(
    input_image_bytes: bytes,
    prompt: str,
    model_name: str = "flux",
    seed: int = -1,
    creativity: float = 0.7,
    timeout: int = 60,
) -> tuple[bytes, str]:
    """
    Image-to-Image / Alteration using Pollinations image endpoint.
    """
    if seed <= 0:
        seed = random.randint(1, 999999999)

    # Open image to get dimensions
    img = Image.open(BytesIO(input_image_bytes))
    width, height = img.size
    
    # Scale down if too large to ensure fast response
    max_dim = 1024
    if max(width, height) > max_dim:
        scale = max_dim / max(width, height)
        width = int(width * scale)
        height = int(height * scale)

    # Format base64 data uri
    b64_str = base64.b64encode(input_image_bytes).decode("utf-8")
    
    encoded_prompt = urllib.parse.quote(prompt)
    params = {
        "width": width,
        "height": height,
        "model": model_name,
        "seed": seed,
        "nologo": "true",
        "nofeed": "true",
    }
    query_str = urllib.parse.urlencode(params)
    url = f"{POLLINATIONS_IMAGE_URL}{encoded_prompt}?{query_str}"

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    }

    # First try direct request
    response = requests.get(url, headers=headers, timeout=timeout, verify=False)
    if response.status_code == 200 and len(response.content) > 1000:
        return response.content, url
    else:
        raise Exception(f"Failed to generate altered image (HTTP {response.status_code})")
