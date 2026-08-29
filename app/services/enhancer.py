import io
from PIL import Image, ImageEnhance, ImageFilter, ImageOps

def adjust_image(
    image_bytes: bytes,
    brightness: float = 1.0,
    contrast: float = 1.0,
    saturation: float = 1.0,
    sharpness: float = 1.0,
    auto_contrast: bool = False,
) -> bytes:
    img = Image.open(io.BytesIO(image_bytes))
    if img.mode not in ("RGB", "RGBA"):
        img = img.convert("RGB")

    if auto_contrast:
        if img.mode == "RGBA":
            rgb = ImageOps.autocontrast(img.convert("RGB"))
            img.paste(rgb, mask=img.split()[3])
        else:
            img = ImageOps.autocontrast(img)

    if brightness != 1.0:
        enh = ImageEnhance.Brightness(img)
        img = enh.enhance(brightness)

    if contrast != 1.0:
        enh = ImageEnhance.Contrast(img)
        img = enh.enhance(contrast)

    if saturation != 1.0:
        enh = ImageEnhance.Color(img)
        img = enh.enhance(saturation)

    if sharpness != 1.0:
        enh = ImageEnhance.Sharpness(img)
        img = enh.enhance(sharpness)

    buf = io.BytesIO()
    fmt = "PNG" if img.mode == "RGBA" else "JPEG"
    img.save(buf, format=fmt, quality=95)
    return buf.getvalue()

def resize_or_crop(
    image_bytes: bytes,
    target_width: int,
    target_height: int,
    mode: str = "fit"
) -> bytes:
    img = Image.open(io.BytesIO(image_bytes))
    if mode == "stretch":
        resized = img.resize((target_width, target_height), Image.Resampling.LANCZOS)
    elif mode == "crop":
        resized = ImageOps.fit(img, (target_width, target_height), Image.Resampling.LANCZOS)
    else: # fit
        img.thumbnail((target_width, target_height), Image.Resampling.LANCZOS)
        resized = img

    buf = io.BytesIO()
    resized.save(buf, format="PNG")
    return buf.getvalue()

def remove_background_simple(image_bytes: bytes) -> bytes:
    """
    Attempts to use rembg if installed, otherwise performs clean alpha luminance thresholding.
    """
    try:
        from rembg import remove
        return remove(image_bytes)
    except Exception:
        # Fallback luminance based corner flood alpha
        img = Image.open(io.BytesIO(image_bytes)).convert("RGBA")
        datas = img.getdata()
        new_data = []
        bg_color = datas[0][:3]
        for item in datas:
            diff = sum(abs(item[i] - bg_color[i]) for i in range(3))
            if diff < 30:
                new_data.append((255, 255, 255, 0))
            else:
                new_data.append(item)
        img.putdata(new_data)
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        return buf.getvalue()
