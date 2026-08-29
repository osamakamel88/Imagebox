import requests

HF_API_URL_BASE = "https://api-inference.huggingface.co/models/"

DEFAULT_HF_MODELS = {
    "FLUX.1 Schnell (Fast & High Quality)": "black-forest-labs/FLUX.1-schnell",
    "Stable Diffusion 3.5 Large": "stabilityai/stable-diffusion-3.5-large",
    "Stable Diffusion XL Base": "stabilityai/stable-diffusion-xl-base-1.0",
    "Playground v2.5 (Aesthetic)": "playgroundai/playground-v2.5-1024px-aesthetic",
}

def generate_image_huggingface(
    prompt: str,
    api_key: str,
    model_name: str = "black-forest-labs/FLUX.1-schnell",
    negative_prompt: str = "",
    timeout: int = 120,
) -> tuple[bytes, str]:
    if not api_key:
        raise ValueError("Hugging Face API Token is required. Get a free token at https://huggingface.co/settings/tokens")

    endpoint = f"{HF_API_URL_BASE}{model_name}"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "inputs": prompt,
        "parameters": {}
    }
    if negative_prompt:
        payload["parameters"]["negative_prompt"] = negative_prompt

    response = requests.post(endpoint, headers=headers, json=payload, timeout=timeout)
    if response.status_code == 200:
        return response.content, endpoint
    elif response.status_code == 503:
        raise Exception("Model is currently loading on Hugging Face. Please try again in 20 seconds.")
    else:
        raise Exception(f"Hugging Face Error {response.status_code}: {response.text}")
