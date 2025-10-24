import os
import io
import streamlit as st
from PIL import Image

# ------------------------------
# Folders
# ------------------------------
UPLOAD_FOLDER = "uploads"
OUTPUT_FOLDER = "compressed"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# ------------------------------
# Helpers
# ------------------------------
def human_size(size_bytes):
    return f"{size_bytes/1024:.2f} KB"

def compress_image(file_path, output_path, target_kb=None):
    img = Image.open(file_path)
    
    # Convert RGBA → RGB for JPEG
    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        img = img.convert("RGB")
    
    # Step 1: lossless
    img.save(output_path, optimize=True)
    new_size = os.path.getsize(output_path)
    
    # Step 2: lossy if target size set
    if target_kb and new_size > target_kb*1024:
        quality = 90
        while quality >= 30 and new_size > target_kb*1024:
            buf = io.BytesIO()
            img.save(buf, format="JPEG", quality=quality)
            buf.seek(0)
            with open(output_path, "wb") as f:
                f.write(buf.read())
            new_size = os.path.getsize(output_path)
            quality -= 10
    
    return new_size

# ------------------------------
# Streamlit UI
# ------------------------------
st.set_page_config(page_title="Smart Image Compressor", layout="wide")
st.title("🖼️ Smart Image Compressor with Resolution Check")

uploaded_file = st.file_uploader("Upload an image", type=["jpg","jpeg","png"])

if uploaded_file:
    file_name = uploaded_file.name
    temp_path = os.path.join(UPLOAD_FOLDER, file_name)

    with open(temp_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    img = Image.open(temp_path)
    width, height = img.size
    st.write(f"🖼️ Resolution: {width} × {height}")
    original_size = os.path.getsize(temp_path)
    st.info(f"📄 Original size: {human_size(original_size)}")

    # Zoom slider
    zoom = st.slider("Zoom preview", 0.1, 3.0, 1.0)
    img_zoom = img.resize((int(width*zoom), int(height*zoom)))
    st.image(img_zoom)

    # Resolution-based compression suggestion
    threshold_width, threshold_height = 1024, 768
    if width < threshold_width or height < threshold_height:
        st.success("✅ Resolution low → Not recommended to compress")
    else:
        st.warning("⚠️ High resolution → Better to compress")

    # Target size input
    target_kb = st.number_input("Enter target size in KB (optional)", min_value=10, value=50)

    # Compress button
    if st.button("🟢 Compress Now"):
        output_path = os.path.join(OUTPUT_FOLDER, file_name)
        final_size = compress_image(temp_path, output_path, target_kb=target_kb)

        st.success("✅ Compression Done")
        st.write(f"⚡ Final size: {human_size(final_size)}")
        st.write(f"📉 Reduction: {(1 - final_size/original_size)*100:.1f}%")

        # Download button
        with open(output_path, "rb") as f:
            st.download_button(
                "⬇️ Download Compressed Image",
                data=f.read(),
                file_name=file_name,
                mime="image/jpeg"
            )
