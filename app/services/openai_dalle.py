import requests
import io
from PIL import Image

def generate_image_openai(
    prompt: str,
    api_key: str,
    model: str = "dall-e-3",
    size: str = "1024x1024",
    quality: str = "standard",
    timeout: int = 60,
) -> tuple[bytes, str]:
    if not api_key:
        raise ValueError("OpenAI API Key is required. Set it in Settings or config.toml.")

    from openai import OpenAI
    client = OpenAI(api_key=api_key)

    response = client.images.generate(
        model=model,
        prompt=prompt,
        size=size,
        quality=quality if model == "dall-e-3" else "standard",
        n=1,
    )
    image_url = response.data[0].url
    img_resp = requests.get(image_url, timeout=timeout)
    if img_resp.status_code == 200:
        return img_resp.content, image_url
    else:
        raise Exception(f"Failed to fetch image from OpenAI URL: {img_resp.status_code}")

def create_variation_openai(
    image_bytes: bytes,
    api_key: str,
    size: str = "1024x1024",
    timeout: int = 60,
) -> tuple[bytes, str]:
    if not api_key:
        raise ValueError("OpenAI API Key is required.")

    from openai import OpenAI
    client = OpenAI(api_key=api_key)

    # Convert to square PNG under 4MB
    img = Image.open(io.BytesIO(image_bytes)).convert("RGBA")
    img = img.resize((1024, 1024))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    buf.name = "input.png"

    response = client.images.create_variation(
        image=buf,
        n=1,
        size=size,
    )
    image_url = response.data[0].url
    img_resp = requests.get(image_url, timeout=timeout)
    if img_resp.status_code == 200:
        return img_resp.content, image_url
    else:
        raise Exception("Failed to fetch variation image.")
