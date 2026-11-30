"""Al Mirqab - GeoAI wadi mapping for the UAE (UN Water Conference 2026 demo)."""
import base64
import json
from pathlib import Path

import pandas as pd
import pydeck as pdk
import streamlit as st

from content import TEXT, GHAITH_BANK, WORLDS

BASE = Path(__file__).parent
DATA = BASE / "data"
ASSETS = BASE / "assets"

st.set_page_config(page_title="Al Mirqab | المرقاب", page_icon="💧", layout="wide")

# ---------------- style ----------------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;600;700&family=IBM+Plex+Sans:wght@400;600;700&display=swap');
html, body, [class*="css"], .stMarkdown, .stButton, .stRadio {font-family: 'IBM Plex Sans Arabic', 'IBM Plex Sans', sans-serif;}
.mq-hero {background:#0F1F2B; color:#F4EDE2; padding:28px 32px; border-radius:20px; margin-bottom:18px;}
.mq-hero h1 {margin:0; font-size:44px; color:#F4EDE2;}
.mq-hero p {margin:6px 0 0; font-size:19px; color:#D9E4E8;}
.mq-card {background:#F4EDE2; color:#1B2730; padding:18px 20px; border-radius:16px; height:100%;}
.mq-card h3 {margin:0 0 6px; font-size:20px; color:#1F6F8B;}
.mq-big {font-size:34px; font-weight:700; color:#1F6F8B; margin:0;}
.mq-note {font-size:14px; color:#4A5A63;}
.mq-chat-q {background:#E7EEF0; color:#1B2730; padding:10px 14px; border-radius:14px; margin:6px 0;}
.mq-chat-a {background:#1F6F8B; color:#FFFFFF; padding:10px 14px; border-radius:14px; margin:6px 0;}
</style>
""",
    unsafe_allow_html=True,
)

# ---------------- language ----------------
lang_label = st.sidebar.radio("Language / اللغة", ["English", "العربية"], horizontal=True)
L = "ar" if lang_label == "العربية" else "en"
T = TEXT[L]
if L == "ar":
    st.markdown(
        "<style>.main .block-container, section[data-testid='stSidebar'] {direction: rtl; text-align: right;}</style>",
        unsafe_allow_html=True,
    )


def svg_img(path: Path, width: int) -> str:
    b64 = base64.b64encode(path.read_bytes()).decode()
    return f'<img src="data:image/svg+xml;base64,{b64}" width="{width}">'


@st.cache_data
def load_geojson(name: str):
    p = DATA / name
    if not p.exists():
        return None
    return json.loads(p.read_text())


# ---------------- navigation ----------------
st.sidebar.markdown(svg_img(ASSETS / "ghaith.svg", 90), unsafe_allow_html=True)
st.sidebar.markdown(f"### {T['app_name']}")
page = st.sidebar.radio(T["nav_label"], T["pages"], label_visibility="collapsed")
st.sidebar.caption(T["sidebar_note"])


# ---------------- pages ----------------
def page_home():
    st.markdown(
        f'<div class="mq-hero"><h1>{T["app_name"]}</h1><p>{T["tagline"]}</p></div>',
        unsafe_allow_html=True,
    )
    c1, c2, c3 = st.columns(3)
    for col, (big, title, body) in zip((c1, c2, c3), T["home_cards"]):
        col.markdown(
            f'<div class="mq-card"><p class="mq-big">{big}</p><h3>{title}</h3><p>{body}</p></div>',
            unsafe_allow_html=True,
        )
    st.write("")
    st.subheader(T["how_title"])
    for i, step in enumerate(T["how_steps"], 1):
        st.markdown(f"**{i}.** {step}")
    st.info(T["safety"])


def page_map():
    st.header(T["map_title"])
    st.caption(T["map_caption"])
    view = st.radio(T["map_view_label"], T["map_views"], horizontal=True)
    show_fuj = view == T["map_views"][0]

    emirates = load_geojson("emirates.geojson")
    layers = []
    if emirates:
        layers.append(pdk.Layer("GeoJsonLayer", emirates, stroked=True, filled=False,
                                get_line_color=[181, 101, 58], line_width_min_pixels=1.5))
    if show_fuj:
        wadis = load_geojson("fujairah_wadis.geojson")
        center = dict(latitude=25.35, longitude=56.25, zoom=9.2)
    else:
        wadis = load_geojson("uae_wadis.geojson")
        center = dict(latitude=24.9, longitude=55.7, zoom=7)
    if wadis is None:
        st.warning(T["missing_data"])
    else:
        layers.append(pdk.Layer(
            "GeoJsonLayer", wadis, stroked=True, filled=False, pickable=True,
            get_line_color="[31, 111 + properties.order * 15, 139 + properties.order * 15]",
            get_line_width="properties.order * properties.order * 6",
            line_width_min_pixels=1, line_width_max_pixels=6,
        ))
    st.pydeck_chart(pdk.Deck(
        layers=layers,
        initial_view_state=pdk.ViewState(pitch=0, **center),
        map_style="light",
        tooltip={"text": T["tooltip"]},
    ), use_container_width=True)
    st.caption(T["map_legend"])
    st.caption(T["map_sources"])


def page_upload():
    st.header(T["upload_title"])
    st.write(T["upload_intro"])
    st.info(T["upload_soon"])


def page_results():
    st.header(T["results_title"])
    st.write(T["results_intro"])
    df = pd.DataFrame(T["results_rows"], columns=T["results_cols"])
    st.dataframe(df, hide_index=True, use_container_width=True)
    st.subheader(T["findings_title"])
    for f in T["findings"]:
        st.markdown(f"- {f}")
    st.subheader(T["uae_title"])
    st.dataframe(pd.DataFrame(T["uae_rows"], columns=T["uae_cols"]), hide_index=True, use_container_width=True)
    st.caption(T["results_note"])


def page_worlds():
    st.header(T["worlds_title"])
    st.write(T["worlds_intro"])
    cols = st.columns(len(WORLDS))
    for col, w in zip(cols, WORLDS):
        col.markdown(
            f'<div class="mq-card"><h3>{w["icon"]} {w["name"][L]}</h3>'
            f'<p><b>{w["liquid"][L]}</b></p><p>{w["text"][L]}</p>'
            f'<p class="mq-note">{w["example"][L]}</p></div>',
            unsafe_allow_html=True,
        )
    st.caption(T["worlds_note"])


def ghaith_answer(q: str) -> str:
    ql = q.lower()
    words = set(ql.replace("?", " ").replace("؟", " ").replace(",", " ").split())

    def hit(k: str) -> bool:
        if " " in k or not k.isascii():
            return k in ql          # phrases and Arabic: substring
        return k in words           # short English words: whole word only ("ai" is not inside "rain")

    best, score = None, 0
    for item in GHAITH_BANK:
        s = sum(1 for k in item["keys"] if hit(k))
        if s > score:
            best, score = item, s
    return best["a"][L] if best else T["ghaith_unknown"]


def page_ghaith():
    c1, c2 = st.columns([1, 3])
    c1.markdown(svg_img(ASSETS / "ghaith.svg", 170), unsafe_allow_html=True)
    with c2:
        st.header(T["ghaith_title"])
        st.write(T["ghaith_intro"])
        st.caption(T["ghaith_rules"])
    q = st.selectbox(T["ghaith_pick"], [""] + T["ghaith_examples"])
    free = st.text_input(T["ghaith_free"])
    ask = free.strip() or q
    if ask:
        st.markdown(f'<div class="mq-chat-q">{ask}</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="mq-chat-a">{ghaith_answer(ask)}</div>', unsafe_allow_html=True)


def page_about():
    st.header(T["about_title"])
    for h, body in T["about_sections"]:
        st.subheader(h)
        st.markdown(body)


PAGES = dict(zip(T["pages"], [page_home, page_map, page_upload, page_results, page_worlds, page_ghaith, page_about]))
PAGES[page]()
