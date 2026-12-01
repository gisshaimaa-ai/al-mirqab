"""Al Mirqab | المرقاب - GeoAI wadi mapping for the UAE (UN Water Conference 2026)."""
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

st.set_page_config(page_title="المرقاب | Al Mirqab", page_icon=str(ASSETS / "logo.png"), layout="wide")
st.markdown(f"<style>{(ASSETS / 'style.css').read_text()}</style>", unsafe_allow_html=True)


def b64(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode()


def svg_img(path: Path, width: int) -> str:
    return f'<img src="data:image/svg+xml;base64,{b64(path)}" width="{width}">'


@st.cache_data
def load_geojson(name: str):
    p = DATA / name
    return json.loads(p.read_text()) if p.exists() else None


# ---------------- sidebar: logo, language, pages ----------------
try:
    st.logo(str(ASSETS / "logo.png"), size="large")
except Exception:
    pass
st.sidebar.markdown(
    f'<div style="text-align:center">{svg_img(ASSETS / "logo.svg", 96)}'
    '<div style="font-size:26px;font-weight:700;color:#F4EDE2;margin-top:6px">المرقاب</div>'
    '<div style="font-family:IBM Plex Mono,monospace;letter-spacing:.35em;color:#4FB3BF;font-size:12px">AL MIRQAB</div></div>',
    unsafe_allow_html=True,
)
lang_label = st.sidebar.radio("Language / اللغة", ["العربية", "English"], horizontal=True)
L = "ar" if lang_label == "العربية" else "en"
T = TEXT[L]
page = st.sidebar.radio(T["nav_label"], T["pages"], label_visibility="collapsed")
st.sidebar.caption(T["sidebar_note"])
if L == "ar":
    st.markdown(
        "<style>.main .block-container, section[data-testid='stSidebar'] .stMarkdown,"
        " section[data-testid='stSidebar'] .stRadio {direction: rtl; text-align: right;}"
        " .mq-kicker, .mq-h {letter-spacing:0 !important; font-family:'IBM Plex Sans Arabic',sans-serif !important;"
        " font-size:15px !important; font-weight:600;}</style>",
        unsafe_allow_html=True,
    )

# ---------------- top bar on every page ----------------
chips = "".join(f'<span class="mq-chip">{c}</span>' for c in T["chips"])
st.markdown(
    f'<div class="mq-top">{svg_img(ASSETS / "logo.svg", 58)}'
    '<div class="mq-brand"><div class="ar">المرقاب</div><div class="en">AL MIRQAB</div></div>'
    f'<div class="mq-chips"><span class="mq-chip"><span class="mq-dot"></span>{T["status"]}</span>{chips}</div></div>',
    unsafe_allow_html=True,
)


def cards(items):
    html = "".join(
        f'<div class="mq-card"><p class="mq-num"><bdi dir="{'ltr' if n.isascii() else 'rtl'}">{n}</bdi></p><h3>{t}</h3><p>{b}</p></div>' for n, t, b in items
    )
    st.markdown(f'<div class="mq-grid">{html}</div>', unsafe_allow_html=True)


# ---------------- pages ----------------
def page_home():
    st.markdown(
        f'<div class="mq-hero"><p class="mq-kicker">{T["kicker"]}</p>'
        f'<h1>{T["hero_a"]} <span>{T["hero_b"]}</span></h1><p>{T["tagline"]}</p></div>',
        unsafe_allow_html=True,
    )
    cards(T["home_cards"])
    st.markdown(f'<p class="mq-h">{T["how_title"]}</p>', unsafe_allow_html=True)
    for i, step in enumerate(T["how_steps"], 1):
        st.markdown(f'<div class="mq-step"><b class="n">0{i}</b><div>{step}</div></div>', unsafe_allow_html=True)
    st.markdown(f'<p class="mq-h">{T["who_title"]}</p>', unsafe_allow_html=True)
    cards(T["who_cards"])
    st.markdown(f'<div class="mq-safety">⚠️ {T["safety"]}</div>', unsafe_allow_html=True)


def page_map():
    st.markdown(f'<p class="mq-h">{T["map_kicker"]}</p>', unsafe_allow_html=True)
    st.subheader(T["map_title"])
    view = st.radio(T["map_view_label"], T["map_views"], horizontal=True, label_visibility="collapsed")
    fuj = view == T["map_views"][0]
    wadis = load_geojson("fujairah_wadis.geojson" if fuj else "uae_wadis.geojson")
    emirates = load_geojson("emirates.geojson")
    center = dict(latitude=25.33, longitude=56.22, zoom=9.3) if fuj else dict(latitude=25.0, longitude=55.9, zoom=7.2)

    layers = []
    if emirates:
        layers.append(pdk.Layer("GeoJsonLayer", emirates, stroked=True, filled=True,
                                get_fill_color=[19, 41, 58, 60], get_line_color=[181, 101, 58, 200],
                                line_width_min_pixels=1.2))
    if wadis is None:
        st.warning(T["missing_data"])
    else:
        # soft glow underneath + bright core on top
        layers.append(pdk.Layer("GeoJsonLayer", wadis, stroked=True, filled=False,
                                get_line_color=[79, 179, 191, 70],
                                get_line_width="properties.order * properties.order * 18",
                                line_width_min_pixels=3, line_width_max_pixels=14))
        layers.append(pdk.Layer("GeoJsonLayer", wadis, stroked=True, filled=False, pickable=True,
                                get_line_color="[60 + properties.order * 25, 200, 220 + properties.order * 5]",
                                get_line_width="properties.order * properties.order * 5",
                                line_width_min_pixels=1, line_width_max_pixels=5))
    st.pydeck_chart(pdk.Deck(layers=layers, initial_view_state=pdk.ViewState(pitch=35, bearing=-8, **center),
                             map_style="dark", tooltip={"text": T["tooltip"]}),
                    use_container_width=True, height=620)
    st.markdown(
        '<div class="mq-legend">'
        f'<span><i style="background:#57C8DC"></i>{T["legend_small"]}</span>'
        f'<span><i style="background:#C8F0F5;height:6px"></i>{T["legend_big"]}</span>'
        f'<span><i style="background:#B5653A"></i>{T["legend_border"]}</span></div>',
        unsafe_allow_html=True,
    )
    st.caption(T["map_sources"])


def page_ai():
    st.markdown(f'<p class="mq-h">{T["ai_kicker"]}</p>', unsafe_allow_html=True)
    st.subheader(T["upload_title"])
    st.write(T["upload_intro"])
    st.info(T["upload_soon"])


def page_results():
    st.markdown(f'<p class="mq-h">{T["results_kicker"]}</p>', unsafe_allow_html=True)
    st.subheader(T["results_title"])
    cards(T["results_cards"])
    st.write(T["results_intro"])
    st.dataframe(pd.DataFrame(T["results_rows"], columns=T["results_cols"]), hide_index=True, use_container_width=True)
    st.markdown(f'<p class="mq-h">{T["findings_title"]}</p>', unsafe_allow_html=True)
    for f in T["findings"]:
        st.markdown(f"- {f}")
    st.markdown(f'<p class="mq-h">{T["uae_title"]}</p>', unsafe_allow_html=True)
    st.dataframe(pd.DataFrame(T["uae_rows"], columns=T["uae_cols"]), hide_index=True, use_container_width=True)
    st.caption(T["results_note"])


def page_worlds():
    st.markdown(f'<p class="mq-h">{T["worlds_kicker"]}</p>', unsafe_allow_html=True)
    st.subheader(T["worlds_title"])
    st.write(T["worlds_intro"])
    html = "".join(
        f'<div class="mq-card"><p class="mq-num" style="font-size:30px">{w["icon"]}</p><h3>{w["name"][L]}</h3>'
        f'<p style="color:#7FE3EC">{w["liquid"][L]}</p><p>{w["text"][L]}</p>'
        f'<p style="color:#8FA9B4;font-size:13px;margin-top:8px">{w["example"][L]}</p></div>'
        for w in WORLDS
    )
    st.markdown(f'<div class="mq-grid">{html}</div>', unsafe_allow_html=True)
    st.caption(T["worlds_note"])


def ghaith_answer(q: str) -> str:
    ql = q.lower()
    words = set(ql.replace("?", " ").replace("؟", " ").replace(",", " ").replace("،", " ").split())

    def hit(k: str) -> bool:
        if " " in k or not k.isascii():
            return k in ql          # phrases and Arabic: substring
        return k in words           # short English words: whole word only

    best, score = None, 0
    for item in GHAITH_BANK:
        s = sum(1 for k in item["keys"] if hit(k))
        if s > score:
            best, score = item, s
    return best["a"][L] if best else T["ghaith_unknown"]


def page_ghaith():
    avatar = str(ASSETS / "ghaith.png")
    c1, c2 = st.columns([1, 4])
    c1.markdown(svg_img(ASSETS / "ghaith.svg", 150), unsafe_allow_html=True)
    with c2:
        st.markdown(f'<p class="mq-h">{T["ghaith_kicker"]}</p>', unsafe_allow_html=True)
        st.subheader(T["ghaith_title"])
        st.write(T["ghaith_intro"])
        st.caption(T["ghaith_rules"])

    if "chat" not in st.session_state or st.session_state.get("chat_lang") != L:
        st.session_state.chat = [("assistant", T["ghaith_hello"])]
        st.session_state.chat_lang = L

    cols = st.columns(3)
    for i, ex in enumerate(T["ghaith_examples"]):
        if cols[i % 3].button(ex, key=f"ex{i}", use_container_width=True):
            st.session_state.chat += [("user", ex), ("assistant", ghaith_answer(ex))]

    q = st.chat_input(T["ghaith_free"])
    if q:
        st.session_state.chat += [("user", q), ("assistant", ghaith_answer(q))]

    for role, msg in st.session_state.chat:
        with st.chat_message(role, avatar=avatar if role == "assistant" else None):
            st.markdown(msg)


def page_about():
    st.markdown(f'<p class="mq-h">{T["about_kicker"]}</p>', unsafe_allow_html=True)
    st.subheader(T["about_title"])
    for h, body in T["about_sections"]:
        st.markdown(f"**{h}**")
        st.markdown(body)


PAGES = dict(zip(T["pages"], [page_home, page_map, page_ai, page_results, page_worlds, page_ghaith, page_about]))
PAGES[page]()
