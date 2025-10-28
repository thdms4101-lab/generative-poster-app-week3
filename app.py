import streamlit as st
import random, math
import numpy as np
from matplotlib.colors import hsv_to_rgb, to_rgb
import matplotlib.pyplot as plt
from io import BytesIO

# --- Original Functions (Copied Exactly) ---

def blob(center=(0.5, 0.5), r=0.3, points=200, wobble=0.15):
    """Generate a wobbly closed shape around a center with base radius r."""
    angles = np.linspace(0, 2*math.pi, points, endpoint=False)
    radii  = r * (1 + wobble*(np.random.rand(points)-0.5))
    x = center[0] + radii * np.cos(angles)
    y = center[1] + radii * np.sin(angles)
    return x, y

def heart(center=(0.5, 0.5), r=0.3, points=200, wobble=0.15):
    """Generate coordinates for a wobbly heart shape."""
    t = np.linspace(0, 2*math.pi, points, endpoint=False)
    base_x = 16 * np.sin(t)**3
    base_y = 13 * np.cos(t) - 5 * np.cos(2*t) - 2 * np.cos(3*t) - np.cos(4*t)
    x_norm = base_x / 16.0
    y_norm = base_y / 16.0
    wobble_factor = 1 + wobble*(np.random.rand(points)-0.5)
    x = center[0] + x_norm * r * wobble_factor
    y = center[1] + y_norm * r * wobble_factor
    return x, y

def make_palette(k=6, mode="random", base_h=0.60):
    """Return k colors (RGB) by sampling HSV depending on mode."""
    cols = []
    for _ in range(k):
        if mode == "pastel":
            h = random.random(); s = random.uniform(0.15, 0.35); v = random.uniform(0.90, 1.00)
        elif mode == "vivid":
            h = random.random(); s = random.uniform(0.80, 1.00); v = random.uniform(0.80, 1.00)
        elif mode == "mono":
            h = base_h;       s = random.uniform(0.20, 0.60); v = random.uniform(0.50, 1.00)
        else:
            h = random.random(); s = random.uniform(0.30, 1.00); v = random.uniform(0.50, 1.00)
        cols.append(tuple(hsv_to_rgb([h, s, v])))
    return cols

STYLE_PRESETS = {
    "Minimal":    dict(n_layers=5,  wobble_range=(0.02,0.08), alpha_range=(0.30,0.50), palette_mode="pastel"),
    "Vivid":      dict(n_layers=12, wobble_range=(0.05,0.20), alpha_range=(0.35,0.70), palette_mode="vivid"),
    "NoiseTouch": dict(n_layers=14, wobble_range=(0.12,0.30), alpha_range=(0.25,0.55), palette_mode="mono"),
    "Sweetheart": dict(n_layers=10, wobble_range=(0.02,0.10), alpha_range=(0.25,0.45), palette_mode="vivid", shape="heart"),
}

def generate_poster(style=None, seed=None, save_path=None, dpi=300,
                    n_layers=8,
                    radius_range=(0.15, 0.45),
                    wobble_range=(0.05, 0.25),
                    alpha_range=(0.25, 0.6),
                    figsize=(7,10),
                    background=(0.98,0.98,0.97),
                    palette_mode="pastel",
                    shape="blob"):
    """Create a generative poster with optional style, seed, and export."""
    
    # This logic is great! It applies the preset but still allows
    # individual parameters (like 'shape') to be overridden.
    if style in STYLE_PRESETS:
        preset = STYLE_PRESETS[style]
        n_layers     = preset.get("n_layers", n_layers)
        wobble_range = preset.get("wobble_range", wobble_range)
        alpha_range  = preset.get("alpha_range", alpha_range)
        palette_mode = preset.get("palette_mode", palette_mode)
        shape        = preset.get("shape", shape) # This will be overridden if 'shape' is passed separately

    if seed is not None:
        random.seed(seed); np.random.seed(seed)

    plt.figure(figsize=figsize)
    ax = plt.gca()
    ax.axis('off')
    ax.set_facecolor(background)

    palette = make_palette(6, mode=palette_mode)

    for _ in range(n_layers):
        cx, cy = random.random(), random.random()
        rr  = random.uniform(*radius_range)
        wob = random.uniform(*wobble_range)

        if shape == "heart":
            x, y = heart(center=(cx, cy), r=rr, wobble=wob)
        else: # 'blob' or any other value
            x, y = blob(center=(cx, cy), r=rr, wobble=wob)

        color = random.choice(palette)
        alpha = random.uniform(*alpha_range)
        ax.fill(x, y, color=color, alpha=alpha, edgecolor=(0,0,0,0))

    title_shape = "Heart" if shape == "heart" else "Blob"
    title_style = style or "Custom"
    title = f"Generative Poster • {title_style} ({title_shape})"
    
    ax.text(0.05, 0.95, title,
            fontsize=14, weight='bold', transform=ax.transAxes)
    ax.set_xlim(0,1); ax.set_ylim(0,1)

    fig = plt.gcf()
    # We will NOT use the save_path logic here, Streamlit will handle saving.
    return fig, ax

# --- Streamlit UI ---

st.set_page_config(layout="wide")
st.title("Generative Poster Creator 🎨")

# --- Sidebar Controls ---
st.sidebar.title("Controls")

# 1. Style Preset
style_options = ["Custom"] + list(STYLE_PRESETS.keys())
style = st.sidebar.selectbox("Select Style", style_options)
style_param = None if style == "Custom" else style

# 2. Shape
shape = st.sidebar.selectbox("Shape", ["blob", "heart"], index=1 if style == "Sweetheart" else 0)

# 3. Seed / Reproducibility
st.sidebar.subheader("Reproducibility")
if 'seed' not in st.session_state:
    st.session_state.seed = random.randint(0, 10000)

if st.sidebar.button("New Random Layout"):
    st.session_state.seed = random.randint(0, 10000)

seed = st.sidebar.number_input("Current Seed", value=st.session_state.seed, step=1)
st.session_state.seed = seed


# 4. Fine-Tuning (These will be overridden by a Preset if not "Custom")
st.sidebar.subheader("Fine-Tuning")
st.sidebar.info("These are used for 'Custom' style. They can also override a selected Preset.")

n_layers = st.sidebar.slider("Number of Layers", 1, 30, 8)
palette_mode = st.sidebar.selectbox("Palette Mode", ["random", "pastel", "vivid", "mono"], index=1)
radius_range = st.sidebar.slider("Radius (Min/Max)", 0.1, 1.0, (0.15, 0.45))
wobble_range = st.sidebar.slider("Wobble (Min/Max)", 0.0, 1.0, (0.05, 0.25))
alpha_range = st.sidebar.slider("Transparency (Min/Max)", 0.0, 1.0, (0.25, 0.6))
bg_hex = st.sidebar.color_picker("Background Color", "#F9F9F7")
bg_rgb = to_rgb(bg_hex) # Convert hex to matplotlib-friendly (0-1) RGB

# --- Main Area (Generate and Display Plot) ---

# We pass ALL UI values to the function.
# The function itself will correctly prioritize the 'style' preset
# but still accept overrides for 'shape', 'n_layers', etc.
fig, _ = generate_poster(
    style=style_param,
    seed=seed,
    n_layers=n_layers,
    radius_range=radius_range,
    wobble_range=wobble_range,
    alpha_range=alpha_range,
    background=bg_rgb,
    palette_mode=palette_mode,
    shape=shape
)

st.pyplot(fig)

# --- Download Button ---
buf = BytesIO()
fig.savefig(buf, format="png", dpi=300, bbox_inches="tight", pad_inches=0.1, facecolor=bg_rgb)

st.sidebar.download_button(
    label="Download Poster (PNG)",
    data=buf.getvalue(),
    file_name=f"poster_{style_param or 'custom'}_{shape}_{seed}.png",
    mime="image/png"
)
