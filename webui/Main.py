import os
import sys
import base64
import io
import time
from PIL import Image
import streamlit as st

# Setup paths
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from app.config import get_config, save_config
from app.utils.storage import (
    save_image_to_gallery,
    get_gallery_history,
    delete_gallery_item,
    init_storage
)
from app.services.pollinations import (
    generate_image_pollinations,
    alter_image_pollinations,
    ASPECT_RATIOS,
    MODELS as POLLINATIONS_MODELS
)
from app.services.huggingface import generate_image_huggingface, DEFAULT_HF_MODELS
from app.services.openai_dalle import generate_image_openai, create_variation_openai
from app.services.enhancer import adjust_image, remove_background_simple, resize_or_crop
from app.services.prompt_refiner import STYLE_PRESETS, apply_style_preset, expand_prompt_ai

# Page Config
st.set_page_config(
    page_title="ImageBox — AI Image Studio",
    page_icon="🎨",
    layout="wide",
    initial_sidebar_state="collapsed",
    menu_items={
        "Report a bug": "https://www.linkedin.com/in/osama-kamel-dev/",
        "About": "# ImageBox\nAI Image Generation & Editing Suite\n\nDeveloped & Customized by **Recode Developments**\n[LinkedIn](https://www.linkedin.com/in/osama-kamel-dev/)",
    },
)

# Load CSS
css_file = os.path.join(ROOT_DIR, "webui", "styles.css")
if os.path.exists(css_file):
    with open(css_file, "r", encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

init_storage()
cfg = get_config()

# Helper for logo
def get_base64_logo():
    logo_path = os.path.join(ROOT_DIR, "webui", "logo.jpg")
    if os.path.exists(logo_path):
        try:
            with open(logo_path, "rb") as f:
                return base64.b64encode(f.read()).decode("utf-8")
        except Exception:
            return ""
    return ""

# Top Header
logo_b64 = get_base64_logo()
logo_html = f'<img src="data:image/jpeg;base64,{logo_b64}" style="height: 52px; border-radius: 10px; margin-right: 15px; vertical-align: middle; box-shadow: 0 2px 10px rgba(0,0,0,0.08);">' if logo_b64 else ''

st.markdown(
    f"""
    <div class="imagebox-header">
        {logo_html}
        <div>
            <h1 class="imagebox-title" style="display: inline-block;">ImageBox</h1>
            <span class="imagebox-badge">AI Image Studio</span>
            <div class="imagebox-subtitle">
                Automated AI Image Generation, Alteration & Enhancement Suite • by 
                <a href="https://www.linkedin.com/in/osama-kamel-dev/" target="_blank" style="color: #2e7d32; font-weight: bold; text-decoration: none;">Recode Developments</a>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

# Main Studio Tabs
tab_t2i, tab_i2i, tab_enhance, tab_gallery, tab_settings = st.tabs([
    "🎨 Text to Image",
    "🖌️ Image to Image & Alter Edits",
    "✨ AI Image Enhancers",
    "📁 Gallery & History",
    "⚙️ Settings & Free APIs"
])

# ==============================================================================
# TAB 1: TEXT TO IMAGE
# ==============================================================================
with tab_t2i:
    col_input, col_output = st.columns([1.1, 1.2], gap="large")

    with col_input:
        st.markdown("### 📝 Image Prompt")
        user_prompt = st.text_area(
            "Describe the image you want to create:",
            value=st.session_state.get("t2i_prompt", "A futuristic city in the desert with lush green vertical gardens, neon lights at twilight, cinematic lighting, 8k"),
            height=110,
            placeholder="e.g. A cute red panda wearing astronaut suit on Mars, digital art 3D render..."
        )

        col_p1, col_p2 = st.columns([1, 1])
        with col_p1:
            if st.button("✨ Enhance Prompt with AI", use_container_width=True, help="Automatically enriches your prompt with photorealistic & artistic details"):
                with st.spinner("Refining prompt..."):
                    refined = expand_prompt_ai(user_prompt)
                    st.session_state["t2i_prompt"] = refined
                    st.rerun()

        with col_p2:
            if st.button("🎲 Random Surprise Prompt", use_container_width=True):
                samples = [
                    "A mystical emerald crystal dragon perched on a mossy cliff at sunset, fantasy art, volumetric fog",
                    "Modern minimalist coffee shop interior in Tokyo, warm wooden aesthetics, rain on window, cinematic",
                    "Close-up portrait of an ancient robotic explorer with glowing cyan eyes, weathered metallic armor, 8k",
                    "A whimsical floating island covered in cherry blossoms and waterfalls, Miyazaki Ghibli anime style",
                    "Luxury sportscar concept in iridescent green finish driving along Dubai skyline at night, hyperrealistic"
                ]
                import random
                st.session_state["t2i_prompt"] = random.choice(samples)
                st.rerun()

        st.markdown("---")
        st.markdown("### 🎨 Style & Composition")

        col_s1, col_s2 = st.columns(2)
        with col_s1:
            selected_style = st.selectbox(
                "Style Preset:",
                options=list(STYLE_PRESETS.keys()),
                index=1,
                help="Applies fine-tuned artistic prompts"
            )
        with col_s2:
            selected_aspect = st.selectbox(
                "Aspect Ratio:",
                options=list(ASPECT_RATIOS.keys()),
                index=0,
                help="Choose format for YouTube, Reels, TikTok, or Instagram"
            )

        with st.expander("🛠️ Advanced Settings (Model, Seed, Negative Prompt)"):
            current_provider = cfg.get("app", {}).get("default_provider", "pollinations")
            provider_choice = st.selectbox(
                "Engine Provider:",
                options=["pollinations (100% Free / Default)", "huggingface (Free Token)", "openai (DALL-E 3)"],
                index=0
            )

            if "pollinations" in provider_choice:
                model_choice = st.selectbox("Pollinations Model:", options=list(POLLINATIONS_MODELS.keys()), index=0)
                active_model = POLLINATIONS_MODELS[model_choice]
            elif "huggingface" in provider_choice:
                active_model = st.selectbox("HuggingFace Model:", options=list(DEFAULT_HF_MODELS.values()), index=0)
            else:
                active_model = "dall-e-3"

            seed_val = st.number_input("Seed (-1 for random):", value=-1, step=1)
            neg_prompt = st.text_input("Negative Prompt (elements to avoid):", value="blurry, distorted, low quality, deformed hands")

        generate_btn = st.button("🚀 Generate Image", type="primary", use_container_width=True)

    with col_output:
        st.markdown("### 🖼️ Result")
        result_container = st.container(border=True)

        if generate_btn:
            if not user_prompt.strip():
                st.warning("Please enter a prompt first!")
            else:
                with st.spinner("🎨 Creating your image... Please wait a moment"):
                    final_styled_prompt = apply_style_preset(user_prompt, selected_style)
                    try:
                        start_t = time.time()
                        if "pollinations" in provider_choice:
                            img_bytes, final_url = generate_image_pollinations(
                                prompt=final_styled_prompt,
                                aspect_ratio=selected_aspect,
                                model_name=active_model,
                                seed=seed_val,
                                negative_prompt=neg_prompt,
                            )
                            used_provider = "Pollinations AI (Free)"
                        elif "huggingface" in provider_choice:
                            hf_key = cfg.get("providers", {}).get("huggingface", {}).get("api_key", "")
                            img_bytes, final_url = generate_image_huggingface(
                                prompt=final_styled_prompt,
                                api_key=hf_key,
                                model_name=active_model,
                                negative_prompt=neg_prompt,
                            )
                            used_provider = "Hugging Face"
                        else:
                            oai_key = cfg.get("providers", {}).get("openai", {}).get("api_key", "")
                            size_map = {"1:1 (Square)": "1024x1024", "16:9 (Landscape / YouTube)": "1792x1024", "9:16 (Portrait / Reels & TikTok)": "1024x1792"}
                            size_str = size_map.get(selected_aspect, "1024x1024")
                            img_bytes, final_url = generate_image_openai(
                                prompt=final_styled_prompt,
                                api_key=oai_key,
                                size=size_str
                            )
                            used_provider = "OpenAI DALL-E 3"

                        elapsed = round(time.time() - start_t, 2)
                        saved_path = save_image_to_gallery(
                            image_bytes=img_bytes,
                            prompt=user_prompt,
                            provider=used_provider,
                            model=active_model,
                            aspect_ratio=selected_aspect,
                            extra_meta={"style": selected_style, "duration_s": elapsed}
                        )

                        st.session_state["latest_t2i"] = {
                            "bytes": img_bytes,
                            "path": saved_path,
                            "prompt": user_prompt,
                            "provider": used_provider,
                            "time": elapsed
                        }
                    except Exception as e:
                        st.error(f"Generation failed: {str(e)}")

        if "latest_t2i" in st.session_state:
            latest = st.session_state["latest_t2i"]
            with result_container:
                st.image(latest["bytes"], use_container_width=True, caption=f"Generated via {latest['provider']} in {latest['time']}s")
                
                col_d1, col_d2 = st.columns(2)
                with col_d1:
                    st.download_button(
                        label="💾 Download Image (PNG)",
                        data=latest["bytes"],
                        file_name=f"imagebox_{int(time.time())}.png",
                        mime="image/png",
                        use_container_width=True
                    )
                with col_d2:
                    st.success("✅ Saved to Gallery!")
        else:
            with result_container:
                st.info("Enter a prompt on the left and click **'Generate Image'** to create your artwork!")


# ==============================================================================
# TAB 2: IMAGE TO IMAGE & ALTER EDITS
# ==============================================================================
with tab_i2i:
    st.markdown("### 🖌️ Upload Image & Alter with AI Prompts")
    st.caption("Upload any photo or illustration and instruct the AI to modify clothes, background, art style, or details!")

    col_upload_left, col_upload_right = st.columns([1, 1], gap="large")

    with col_upload_left:
        uploaded_file = st.file_uploader(
            "Upload Base Image (JPG, PNG, WebP):",
            type=["jpg", "jpeg", "png", "webp"],
            key="i2i_uploader"
        )
        
        if uploaded_file:
            input_bytes = uploaded_file.read()
            st.image(input_bytes, caption="Uploaded Original Image", use_container_width=True)

            alter_prompt = st.text_area(
                "Describe the changes or new style:",
                placeholder="e.g. Turn into an oil painting with dramatic sunlight, or Change the background to a futuristic Tokyo street...",
                value="Transform this image into high-end cinematic photorealistic quality with professional studio lighting"
            )

            col_i_s1, col_i_s2 = st.columns(2)
            with col_i_s1:
                i2i_model = st.selectbox("Transformation Engine:", options=["flux", "flux-realism", "flux-anime", "flux-3d", "turbo"], index=0)
            with col_i_s2:
                creativity_val = st.slider("Creativity / Change Strength:", min_value=0.1, max_value=1.0, value=0.7, step=0.05)

            alter_btn = st.button("✨ Apply AI Alteration", type="primary", use_container_width=True)

    with col_upload_right:
        st.markdown("### 🖼️ Altered Image Result")
        i2i_container = st.container(border=True)

        if uploaded_file and 'alter_btn' in locals() and alter_btn:
            if not alter_prompt.strip():
                st.warning("Please provide instructions for the alteration!")
            else:
                with st.spinner("🎨 Applying AI transformations..."):
                    try:
                        start_t = time.time()
                        altered_bytes, _ = alter_image_pollinations(
                            input_image_bytes=input_bytes,
                            prompt=alter_prompt,
                            model_name=i2i_model,
                            creativity=creativity_val
                        )
                        elapsed = round(time.time() - start_t, 2)
                        saved_path = save_image_to_gallery(
                            image_bytes=altered_bytes,
                            prompt=f"[Image-to-Image Alteration] {alter_prompt}",
                            provider="Pollinations I2I",
                            model=i2i_model,
                            aspect_ratio="Custom",
                            extra_meta={"alter_prompt": alter_prompt, "duration_s": elapsed}
                        )
                        st.session_state["latest_i2i"] = {
                            "bytes": altered_bytes,
                            "path": saved_path,
                            "prompt": alter_prompt,
                            "time": elapsed
                        }
                    except Exception as e:
                        st.error(f"Alteration error: {str(e)}")

        if "latest_i2i" in st.session_state:
            latest_i = st.session_state["latest_i2i"]
            with i2i_container:
                st.image(latest_i["bytes"], use_container_width=True, caption=f"Altered in {latest_i['time']}s")
                st.download_button(
                    label="💾 Download Altered Image",
                    data=latest_i["bytes"],
                    file_name=f"imagebox_altered_{int(time.time())}.png",
                    mime="image/png",
                    use_container_width=True
                )
        else:
            with i2i_container:
                st.info("Upload an image on the left and click **'Apply AI Alteration'** to preview results here.")


# ==============================================================================
# TAB 3: AI IMAGE ENHANCERS
# ==============================================================================
with tab_enhance:
    st.markdown("### ✨ Image Utility & Enhancement Tools")
    st.caption("1-click background removal, color grading, contrast, and super-sharpness enhancement.")

    enhance_file = st.file_uploader(
        "Upload image to enhance or edit:",
        type=["jpg", "jpeg", "png", "webp"],
        key="enhancer_uploader"
    )

    if enhance_file:
        raw_bytes = enhance_file.read()
        col_enh_1, col_enh_2 = st.columns([1, 1], gap="large")

        with col_enh_1:
            st.markdown("#### 🎛️ Adjustments")
            st.image(raw_bytes, caption="Source Image", use_container_width=True)

            b_val = st.slider("Brightness:", 0.5, 2.0, 1.0, 0.05)
            c_val = st.slider("Contrast:", 0.5, 2.0, 1.0, 0.05)
            s_val = st.slider("Color Saturation:", 0.0, 2.5, 1.0, 0.05)
            sh_val = st.slider("Sharpness & Clarity:", 0.5, 3.0, 1.0, 0.1)
            auto_c = st.checkbox("Apply Auto Color Balance", value=True)

            col_btn_1, col_btn_2 = st.columns(2)
            with col_btn_1:
                apply_enh_btn = st.button("✨ Apply Adjustments", use_container_width=True)
            with col_btn_2:
                rem_bg_btn = st.button("✂️ Remove Background", use_container_width=True)

        with col_enh_2:
            st.markdown("#### 🖼️ Enhanced Output")
            enh_container = st.container(border=True)

            if apply_enh_btn:
                with st.spinner("Processing..."):
                    proc_bytes = adjust_image(raw_bytes, brightness=b_val, contrast=c_val, saturation=s_val, sharpness=sh_val, auto_contrast=auto_c)
                    st.session_state["latest_enhance"] = proc_bytes

            if rem_bg_btn:
                with st.spinner("Removing background..."):
                    proc_bytes = remove_background_simple(raw_bytes)
                    st.session_state["latest_enhance"] = proc_bytes

            if "latest_enhance" in st.session_state:
                with enh_container:
                    st.image(st.session_state["latest_enhance"], use_container_width=True)
                    st.download_button(
                        label="💾 Download Enhanced Image",
                        data=st.session_state["latest_enhance"],
                        file_name=f"imagebox_enhanced_{int(time.time())}.png",
                        mime="image/png",
                        use_container_width=True
                    )
            else:
                with enh_container:
                    st.info("Adjust sliders or click 'Remove Background' to see result.")


# ==============================================================================
# TAB 4: GALLERY & HISTORY
# ==============================================================================
with tab_gallery:
    st.markdown("### 📁 Creation Gallery & History")
    history_items = get_gallery_history()

    if not history_items:
        st.info("No generated images yet. Create your first image in the 'Text to Image' tab!")
    else:
        st.caption(f"Showing {len(history_items)} generated assets. Stored locally in `storage/outputs/`.")
        
        # Grid layout with 3 columns
        cols = st.columns(3)
        for idx, item in enumerate(history_items):
            with cols[idx % 3]:
                with st.container(border=True):
                    filepath = item.get("filepath", "")
                    if os.path.exists(filepath):
                        st.image(filepath, use_container_width=True)
                    st.markdown(f"**Prompt:** *{item.get('prompt', '')[:120]}...*")
                    st.caption(f"Engine: `{item.get('provider', '')}` • {item.get('created_at', '')}")

                    if os.path.exists(filepath):
                        with open(filepath, "rb") as img_f:
                            file_data = img_f.read()
                        
                        col_g1, col_g2 = st.columns([1, 1])
                        with col_g1:
                            st.download_button(
                                label="⬇️ Download",
                                data=file_data,
                                file_name=item.get("filename", "image.png"),
                                mime="image/png",
                                key=f"dl_{idx}_{item.get('filename')}",
                                use_container_width=True
                            )
                        with col_g2:
                            if st.button("🗑️ Delete", key=f"del_{idx}_{item.get('filename')}", use_container_width=True):
                                delete_gallery_item(item.get("filename"))
                                st.rerun()


# ==============================================================================
# TAB 5: SETTINGS & FREE APIS GUIDE
# ==============================================================================
with tab_settings:
    st.markdown("### ⚙️ Engine Providers & API Key Configuration")

    with st.expander("🆓 Complete Guide to Free Image API Sources (Click to Read)", expanded=True):
        st.markdown(
            """
            ### 1. **Pollinations AI (Default — 100% Free)**
            - **Cost**: 100% Free with zero rate limits.
            - **API Key**: None needed! It works right out of the box.
            - **Models**: FLUX, FLUX Realism, FLUX Anime, FLUX 3D, and Turbo.

            ---

            ### 2. **Hugging Face Serverless Inference (Free Tier)**
            - **Cost**: Free tier includes 30,000+ monthly requests.
            - **How to get key**:
              1. Create a free account at [huggingface.co](https://huggingface.co).
              2. Go to **Settings -> Access Tokens**.
              3. Click **Create new token** (Role: `Read`).
              4. Copy and paste into the HuggingFace API Key field below!

            ---

            ### 3. **Together AI & Fal.ai (Free Trial Credits)**
            - **Together AI**: Gives free **$5 credits** upon sign-up (enough for ~2,500 FLUX.1 Schnell generations).
            - **Fal.ai**: Offers developer trial credits for ultra-fast FLUX Pro models.
            """
        )

    st.markdown("---")
    st.markdown("### 🔑 Configure Your API Keys")

    cfg = get_config()
    providers = cfg.get("providers", {})

    with st.form("settings_form"):
        hf_key = st.text_input("Hugging Face API Token (Free):", value=providers.get("huggingface", {}).get("api_key", ""), type="password")
        oai_key = st.text_input("OpenAI API Key (DALL-E 3):", value=providers.get("openai", {}).get("api_key", ""), type="password")
        stab_key = st.text_input("Stability AI Key (SD 3.5):", value=providers.get("stability", {}).get("api_key", ""), type="password")
        together_key = st.text_input("Together AI Key (FLUX):", value=providers.get("together", {}).get("api_key", ""), type="password")

        save_btn = st.form_submit_button("💾 Save All Settings", type="primary")

        if save_btn:
            providers.setdefault("huggingface", {})["api_key"] = hf_key.strip()
            providers.setdefault("openai", {})["api_key"] = oai_key.strip()
            providers.setdefault("stability", {})["api_key"] = stab_key.strip()
            providers.setdefault("together", {})["api_key"] = together_key.strip()
            cfg["providers"] = providers
            save_config(cfg)
            st.success("✅ Settings saved successfully to `config.toml`!")


# ==============================================================================
# FOOTER
# ==============================================================================
st.markdown(
    """
    <div class="imagebox-footer">
        Made with ❤️ by 
        <a href="https://www.linkedin.com/in/osama-kamel-dev/" target="_blank" 
           style="color: #2e7d32; font-weight: bold; text-decoration: none;">
            Recode Developments (Osama Kamel) 🔗
        </a>
    </div>
    """,
    unsafe_allow_html=True
)
