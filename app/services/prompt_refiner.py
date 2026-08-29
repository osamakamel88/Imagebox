import requests

STYLE_PRESETS = {
    "None (Raw Prompt)": "{prompt}",
    "📸 Photorealistic / Ultra HD": "hyper-realistic photograph of {prompt}, 8k resolution, professional DSLR photography, cinematic natural lighting, intricate details, highly detailed textures, master photography",
    "🎬 Cinematic Movie": "cinematic still from a Hollywood movie depicting {prompt}, anamorphic lens flare, dramatic volumetric lighting, 35mm film grain, atmospheric depth, color graded",
    "✨ 3D Disney / Pixar Animation": "charming 3D animated character and scene of {prompt}, Pixar style, subsurface scattering, cute expression, vibrant soft colors, Unreal Engine 5 render, raytraced lighting",
    "🎌 Japanese Anime / Makoto Shinkai": "breathtaking anime artwork of {prompt}, Makoto Shinkai aesthetic, vibrant sky, rich pastel colors, detailed anime illustration, trending on Pixiv",
    "🌆 Cyberpunk / Neon City": "futuristic cyberpunk scenery of {prompt}, glowing neon lights, holographic reflections, wet rainy asphalt, dark sci-fi aesthetic, high tech dystopian",
    "📦 Minimalist Product / Studio": "minimalist studio product photography of {prompt}, clean neutral pastel background, soft diffused box lighting, high-end commercial advertising shot",
    "🎨 Classical Oil Painting": "masterpiece oil painting of {prompt}, textured canvas, expressive brush strokes, dynamic impasto technique, Rembrandt lighting, museum quality art",
    "🏷️ Vector Logo / Brand Graphic": "modern minimalist vector logo icon of {prompt}, flat design, bold clean lines, sleek corporate branding, isolated on plain white background",
    "🌌 Dark Fantasy / RPG": "epic dark fantasy digital illustration of {prompt}, mystical foggy atmosphere, glowing runes, intricate armor, Elden Ring concept art style",
}

def apply_style_preset(prompt: str, style_name: str) -> str:
    template = STYLE_PRESETS.get(style_name, "{prompt}")
    return template.replace("{prompt}", prompt)

def expand_prompt_ai(simple_prompt: str, style: str = "photorealistic") -> str:
    """
    Refines and enriches a simple prompt using free LLM or smart heuristic expansion.
    """
    try:
        # Try free Pollinations text API
        url = "https://text.pollinations.ai/"
        system_msg = "You are an expert AI image prompt engineer. Convert the user's brief idea into a rich, descriptive, high-quality image generation prompt (around 30-50 words). Return ONLY the refined prompt text, no intro, no quotes."
        full_query = f"{system_msg}\n\nUser Idea: {simple_prompt}\nDesired Style: {style}"
        
        resp = requests.get(f"{url}{requests.utils.quote(full_query)}", timeout=10, verify=False)
        if resp.status_code == 200 and len(resp.text.strip()) > 10:
            return resp.text.strip().strip('"').strip("'")
    except Exception:
        pass

    # Fallback to rich template expansion
    return f"highly detailed, professional composition of {simple_prompt}, beautiful balanced lighting, rich textures, 8k resolution, award winning visual masterpiece"
