"""Photo Geo Detective — Streamlit UI.

Upload a photo → vision model returns structured JSON → render map + clue panels.

CSP concepts demonstrated:
  * Abstraction:    analyzer.analyze() hides the AI API call
  * Algorithm:      prompts.SYSTEM_PROMPT defines model behavior
  * Data privacy:   no image is stored server-side; we never log image bytes
  * Big data:       a single API call exposes a multi-billion-param model
"""
from __future__ import annotations

import io
import json
from typing import Any

import folium
import streamlit as st
from PIL import Image
from streamlit_folium import st_folium

from analyzer import AnalyzerConfig, analyze


st.set_page_config(
    page_title="Photo Geo Detective",
    page_icon="🌍",
    layout="wide",
)


def _secret(name: str, default: str = "") -> str:
    try:
        return st.secrets.get(name, default)
    except Exception:
        return default


# ---------- Sidebar: provider + key ----------
st.sidebar.title("🛠️  Settings")
default_provider = _secret("PROVIDER", "azure")
providers = ["azure", "openai", "anthropic"]
provider = st.sidebar.selectbox(
    "AI provider",
    providers,
    index=providers.index(default_provider) if default_provider in providers else 0,
)

if provider == "azure":
    azure_endpoint = st.sidebar.text_input(
        "Azure endpoint",
        value=_secret("AZURE_OPENAI_ENDPOINT"),
        help="e.g. https://my-resource.openai.azure.com",
    )
    api_key = st.sidebar.text_input(
        "AZURE_OPENAI_API_KEY",
        value=_secret("AZURE_OPENAI_API_KEY"),
        type="password",
    )
    deployment = st.sidebar.text_input(
        "Deployment name",
        value=_secret("AZURE_OPENAI_DEPLOYMENT", "gpt-4o"),
        help="The deployment name you set in Azure AI Foundry (not the model id).",
    )
    api_version = st.sidebar.text_input(
        "API version",
        value=_secret("AZURE_OPENAI_API_VERSION", "2024-10-21"),
    )
elif provider == "openai":
    azure_endpoint = None
    api_key = st.sidebar.text_input(
        "OPENAI_API_KEY", value=_secret("OPENAI_API_KEY"), type="password"
    )
    deployment = st.sidebar.text_input("Model", value="gpt-4o")
    api_version = ""
else:  # anthropic
    azure_endpoint = None
    api_key = st.sidebar.text_input(
        "ANTHROPIC_API_KEY", value=_secret("ANTHROPIC_API_KEY"), type="password"
    )
    deployment = st.sidebar.text_input("Model", value="claude-sonnet-4-5")
    api_version = ""

st.sidebar.markdown("---")
st.sidebar.markdown(
    "**Privacy:** images are sent to the selected AI provider for analysis only. "
    "Nothing is saved on this server."
)

# ---------- Main ----------
st.title("🌍 Photo Geo Detective")
st.caption("Upload a photo. The AI guesses where it was taken — and shows its work.")

upload = st.file_uploader("Choose an image", type=["jpg", "jpeg", "png", "webp"])

col_img, col_map = st.columns([1, 1])

if upload is not None:
    image_bytes = upload.read()
    mime = upload.type or "image/jpeg"

    with col_img:
        st.image(Image.open(io.BytesIO(image_bytes)), use_column_width=True)

    missing = not api_key or (provider == "azure" and not azure_endpoint)
    if missing:
        st.warning("Fill in the provider settings in the sidebar to analyze.")
        st.stop()

    if st.button("🔎 Analyze location", type="primary"):
        with st.spinner("AI is investigating clues..."):
            try:
                result = analyze(
                    image_bytes,
                    mime,
                    AnalyzerConfig(
                        provider=provider,
                        api_key=api_key,
                        model=deployment or None,
                        azure_endpoint=azure_endpoint,
                        azure_api_version=api_version or "2024-10-21",
                    ),
                )
            except Exception as e:  # noqa: BLE001
                st.error(f"Analyzer failed: {e}")
                st.stop()

        st.session_state["result"] = result

# ---------- Render result ----------
result: dict[str, Any] | None = st.session_state.get("result")
if result:
    loc = result.get("location", {})
    lat = float(loc.get("lat", 0) or 0)
    lon = float(loc.get("lon", 0) or 0)
    confidence = float(result.get("confidence", 0) or 0)
    label = result.get("confidence_label", "?")

    with col_map:
        st.subheader(loc.get("place_description") or "Best guess")
        country = loc.get("country", "?")
        region = loc.get("province_or_state", "")
        city = loc.get("city", "")
        st.markdown(
            f"**{country}** · {region or '—'} · {city or '—'}  \n"
            f"**Confidence:** {confidence:.0%}  ({label})"
        )
        st.progress(min(max(confidence, 0.0), 1.0))

        m = folium.Map(location=[lat, lon], zoom_start=5, tiles="OpenStreetMap")
        folium.Marker(
            [lat, lon],
            tooltip=f"Best guess ({confidence:.0%})",
            popup=loc.get("place_description", ""),
            icon=folium.Icon(color="red", icon="star"),
        ).add_to(m)
        for alt in result.get("alternatives", []) or []:
            try:
                a_lat = float(alt["lat"])
                a_lon = float(alt["lon"])
            except (KeyError, TypeError, ValueError):
                continue
            folium.Marker(
                [a_lat, a_lon],
                tooltip=f"{alt.get('place', '?')} ({float(alt.get('probability', 0)):.0%})",
                popup=alt.get("why", ""),
                icon=folium.Icon(color="blue", icon="info-sign"),
            ).add_to(m)
        st_folium(m, height=420, use_container_width=True)

    st.markdown("### 🕵️ Reasoning")
    st.info(result.get("reasoning_summary", ""))

    alts = result.get("alternatives") or []
    if alts:
        st.markdown("### 🔁 Alternative possibilities")
        for alt in alts:
            st.markdown(
                f"- **{alt.get('place', '?')}** "
                f"({float(alt.get('probability', 0)):.0%}) — {alt.get('why', '')}"
            )

    st.markdown("### 🔬 Clue analysis")
    clues = result.get("clues") or {}
    pretty_names = {
        "vegetation": "🌿 Vegetation / plants",
        "architecture": "🏛️ Architecture & decor",
        "language_text": "🔤 Language / text",
        "flags_symbols": "🚩 Flags & symbols",
        "driving_side": "🚗 Driving side",
        "license_plates": "🪪 License plates",
        "people_culture": "👥 People / clothing / culture",
        "functional": "🧰 Functional clues",
    }
    cols = st.columns(2)
    for i, (key, label_) in enumerate(pretty_names.items()):
        c = clues.get(key) or {}
        with cols[i % 2]:
            with st.expander(label_, expanded=False):
                st.markdown(f"**Observed:** {c.get('observed', '—')}")
                impl = c.get("implication", "")
                if impl:
                    st.markdown(f"**Implies:** {impl}")

    caveats = result.get("caveats")
    if caveats:
        st.markdown("### ⚠️ Caveats")
        st.warning(caveats)

    with st.expander("🪧 Raw JSON"):
        st.code(json.dumps(result, indent=2, ensure_ascii=False), language="json")
else:
    st.info("👈 Upload a photo to begin.")
