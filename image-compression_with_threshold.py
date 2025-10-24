import os
import io
import time
import streamlit as st
from PIL import Image

# ------------------------------
# Folder Setup
# ------------------------------
UPLOAD_FOLDER = "uploads"
OUTPUT_FOLDER = "compressed"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# ------------------------------
# Helper Functions
# ------------------------------
def human_size(size_bytes):
    """Convert bytes to KB string"""
    return f"{size_bytes / 1024:.2f} KB"

def compress_image(file_path, output_path, target_kb=200):
    """Compress image to a target size (in KB)"""
    img = Image.open(file_path)

    # Convert RGBA → RGB because JPEG doesn't support alpha channel
    if img.mode == "RGBA":
        img = img.convert("RGB")

    quality = 95
    step = 5
    buf = io.BytesIO()

    # Iteratively reduce quality until target reached
    while quality > 5:
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=quality, optimize=True)
        size_kb = len(buf.getvalue()) / 1024
        if size_kb <= target_kb:
            break
        quality -= step

    with open(output_path, "wb") as f:
        f.write(buf.getvalue())

    return os.path.getsize(output_path)

def get_image_resolution(img):
    """Return image resolution"""
    return img.size  # (width, height)

# ------------------------------
# Streamlit UI
# ------------------------------
st.set_page_config(page_title="Anoud Smart Image Compressor", layout="wide")
st.title("🖼️ Anoud Smart Image Compressor")

uploaded_file = st.file_uploader("📤 Upload an image", type=["jpg", "jpeg", "png"])

if uploaded_file:
    # Save original
    file_name = uploaded_file.name
    original_path = os.path.join(UPLOAD_FOLDER, file_name)
    with open(original_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    img = Image.open(original_path)
    width, height = get_image_resolution(img)
    original_size = os.path.getsize(original_path)
    st.info(f"📄 Original Size: {human_size(original_size)} | Resolution: {width}×{height}")

    # Show uploaded image
    st.image(img, caption="Original Image", use_container_width=True)

    # Resolution check
    if width * height < 800 * 600:
        st.warning("⚠️ Low resolution image — compression not recommended.")
    else:
        st.success("✅ High resolution image — compression is recommended.")

    # Threshold slider
    target_kb = st.slider("🎯 Target Size (KB)", min_value=50, max_value=1000, value=300, step=10)

    # Compress Button
    if st.button("🚀 Compress"):
        # Generate unique name each time (avoids caching)
        timestamp = int(time.time())
        output_path = os.path.join(OUTPUT_FOLDER, f"compressed_{timestamp}_{file_name}")

        final_size = compress_image(original_path, output_path, target_kb=target_kb)

        st.success(f"✅ Compression Complete! {human_size(original_size)} → {human_size(final_size)}")

        # Reload new compressed image
        compressed_img = Image.open(output_path)

        # Side-by-side comparison
        col1, col2 = st.columns(2)
        with col1:
            st.image(original_path, caption="Original Image", use_container_width=True)
        with col2:
            st.image(compressed_img, caption="Compressed Image", use_container_width=True)

        # Download button
        with open(output_path, "rb") as f:
            st.download_button(
                label="⬇️ Download Compressed Image",
                data=f.read(),
                file_name=f"compressed_{file_name}",
                mime="image/jpeg"
            )
