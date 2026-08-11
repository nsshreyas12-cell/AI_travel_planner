"""
app.py
------
Wanderly — AI-Powered Prompt-Based Travel Planner.
Streamlit entry point. Run with:

    streamlit run app.py

Keeps UI concerns here; all business logic lives in src/ and utils/.
"""

from __future__ import annotations

import time

import streamlit as st
import streamlit.components.v1 as components

try:
    import pydeck as pdk
    PYDECK_AVAILABLE = True
except ImportError:
    PYDECK_AVAILABLE = False

from config import settings
from src import ai_engine
from src.offers_ui import render_offers_html
from src.travel_planner import PlanResult, TravelPlannerError, generate_plan
from src.validators import TripFormInput
from utils.formatting import format_currency, plan_to_markdown
from utils.helpers import SESSION_ERROR_KEY, SESSION_FORM_KEY, SESSION_PLAN_KEY, make_plan_cache_key

# --------------------------------------------------------------------------
# Page config + global styling
# --------------------------------------------------------------------------

st.set_page_config(
    page_title="Wanderly — AI Travel Planner",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown('<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">', unsafe_allow_html=True)

CUSTOM_CSS = """
<style>
    :root {
        --dreamy-lavender: #e0c3fc;
        --dreamy-blue: #8ec5fc;
        --dreamy-peach: #fbc2eb;
        --accent-purple: #6C5CE7;
        --accent-purple-dark: #5A4BD1;
        --accent-indigo: #4A3FB5;
        --glass-bg: rgba(255, 255, 255, 0.35);
        --glass-border: rgba(255, 255, 255, 0.6);
        --glass-shadow: rgba(0, 0, 0, 0.1);
        --text-primary: #2d1b4e;
        --text-secondary: #5a4a7a;
        --input-bg: rgba(255, 255, 255, 0.55);
    }

    * {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    .stApp {
        background: linear-gradient(-45deg, #e0c3fc, #8ec5fc, #fbc2eb, #a8edea);
        background-size: 400% 400%;
        animation: gradientBG 15s ease infinite;
        min-height: 100vh;
    }

    @keyframes gradientBG {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }

    #MainMenu, footer {visibility: hidden;}

    .tg-header {
        display: flex;
        justify-content: center;
        align-items: center;
        text-align: center;
        padding: 2rem 0 0.5rem 0;
        animation: fadeInDown 0.8s ease-out;
    }
    .tg-header h1 {
        background: linear-gradient(135deg, #6C5CE7, #a855f7, #ec4899);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-size: 3rem;
        font-weight: 800;
        letter-spacing: -0.03em;
        animation: gradientText 4s ease infinite;
        filter: drop-shadow(0 2px 4px rgba(108, 92, 231, 0.2));
    }
    .tg-subtitle {
        color: var(--text-secondary);
        font-size: 1.15rem;
        font-weight: 500;
        margin-top: 0.3rem;
        animation: fadeInUp 0.8s ease-out 0.2s both;
    }

    @keyframes fadeInDown {
        from { opacity: 0; transform: translateY(-20px); }
        to { opacity: 1; transform: translateY(0); }
    }

    @keyframes fadeInUp {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }

    @keyframes float {
        0%, 100% { transform: translateY(0); }
        50% { transform: translateY(-6px); }
    }

    .tg-header:hover h1 {
        animation: float 2s ease-in-out infinite;
        filter: drop-shadow(0 4px 8px rgba(108, 92, 231, 0.3));
    }

    .tg-hero {
        background: var(--glass-bg);
        backdrop-filter: blur(24px);
        -webkit-backdrop-filter: blur(24px);
        border-radius: 28px;
        padding: 2.8rem;
        border: 1px solid var(--glass-border);
        box-shadow: 0 8px 32px var(--glass-shadow);
        color: var(--text-primary);
        position: relative;
        overflow: hidden;
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }

    .tg-hero::after {
        content: '';
        position: absolute;
        top: -40%;
        right: -20%;
        width: 350px;
        height: 350px;
        background: radial-gradient(circle, rgba(255,255,255,0.5) 0%, transparent 70%);
        border-radius: 50%;
        pointer-events: none;
    }

    .tg-hero:hover {
        transform: translateY(-4px);
        box-shadow: 0 16px 48px rgba(0,0,0,0.15);
    }

    .tg-hero h2 {
        font-size: 2.2rem;
        font-weight: 800;
        margin-bottom: 0.6rem;
        letter-spacing: -0.02em;
    }
    .tg-hero p {
        font-size: 1.05rem;
        font-weight: 400;
        opacity: 0.9;
        line-height: 1.6;
    }

    .tg-card {
        background: rgba(255, 255, 255, 0.5);
        backdrop-filter: blur(18px);
        -webkit-backdrop-filter: blur(18px);
        border-radius: 24px;
        padding: 2.2rem;
        border: 1px solid rgba(255, 255, 255, 0.7);
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.08);
        margin-bottom: 1.5rem;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }

    .tg-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 12px 40px rgba(0, 0, 0, 0.12);
    }

    .tg-card h3 {
        color: var(--text-primary);
        font-weight: 700;
        font-size: 1.3rem;
        margin-bottom: 1.5rem;
    }

    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stSelectbox > div > div > select {
        background: var(--input-bg) !important;
        border: 1px solid rgba(255, 255, 255, 0.8) !important;
        border-radius: 14px !important;
        padding: 0.85rem 1rem !important;
        color: var(--text-primary) !important;
        box-shadow: 0 2px 8px rgba(0,0,0,0.04) !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    }

    .stTextInput > div > div > input:focus,
    .stNumberInput > div > div > input:focus,
    .stSelectbox > div > div > select:focus {
        border-color: var(--accent-purple) !important;
        box-shadow: 0 0 0 4px rgba(108, 92, 231, 0.12), 0 4px 12px rgba(0,0,0,0.06) !important;
        background: rgba(255, 255, 255, 0.8) !important;
        transform: translateY(-1px);
        outline: none;
    }

    .stMultiSelect > div > div > div {
        background: var(--input-bg) !important;
        border: 1px solid rgba(255, 255, 255, 0.8) !important;
        border-radius: 14px !important;
        box-shadow: 0 2px 8px rgba(0,0,0,0.04) !important;
    }

    .stSlider > div > div > div {
        background: rgba(255, 255, 255, 0.5) !important;
        border-radius: 10px !important;
        height: 6px !important;
        border: 1px solid rgba(255,255,255,0.6) !important;
    }

    .stSlider > div > div > div > div > div {
        background: var(--accent-purple) !important;
        border-radius: 50% !important;
        height: 22px !important;
        width: 22px !important;
        box-shadow: 0 4px 12px rgba(108, 92, 231, 0.4) !important;
        border: 3px solid white !important;
        transition: all 0.15s ease !important;
    }

    .stSlider > div > div > div > div > div:active {
        transform: scale(0.9);
        box-shadow: 0 2px 6px rgba(108, 92, 231, 0.3) !important;
    }

    div.stButton > button, div.stDownloadButton > button {
        background: linear-gradient(135deg, var(--accent-purple), var(--accent-indigo)) !important;
        color: white !important;
        border: none !important;
        border-radius: 50px !important;
        padding: 0.95rem 2.2rem !important;
        font-weight: 600 !important;
        font-size: 1rem !important;
        box-shadow: 0 4px 18px rgba(108, 92, 231, 0.35) !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    }

    div.stButton > button:hover, div.stDownloadButton > button:hover {
        transform: scale(1.02) translateY(-2px);
        box-shadow: 0 8px 28px rgba(108, 92, 231, 0.45) !important;
        filter: brightness(1.05);
    }

    div.stButton > button:active, div.stDownloadButton > button:active {
        transform: scale(0.98) translateY(0);
        filter: brightness(0.95);
    }

    .ghost-btn {
        background: rgba(255, 255, 255, 0.4) !important;
        color: var(--text-primary) !important;
        border: 1px solid rgba(255, 255, 255, 0.7) !important;
        border-radius: 50px !important;
        box-shadow: none !important;
    }

    .ghost-btn:hover {
        background: rgba(255, 255, 255, 0.6) !important;
        transform: translateY(-1px);
    }

    .tg-status-badge {
        backdrop-filter: blur(10px);
        background: rgba(255, 255, 255, 0.6);
        border: 1px solid rgba(255, 255, 255, 0.8);
    }

    .tg-demo-banner {
        background: rgba(255, 246, 229, 0.7);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(240, 217, 166, 0.5);
    }

    .stTab {
        background: rgba(255, 255, 255, 0.55) !important;
        backdrop-filter: blur(10px);
        border-radius: 14px !important;
        border: 1px solid rgba(255, 255, 255, 0.7) !important;
    }

    .stMetric {
        background: rgba(255, 255, 255, 0.6) !important;
        backdrop-filter: blur(10px);
        border-radius: 16px !important;
        border: 1px solid rgba(255, 255, 255, 0.8) !important;
    }

    .three-container {
        display: flex;
        justify-content: center;
        align-items: center;
        margin: 1.5rem 0;
        border-radius: 20px;
        overflow: hidden;
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.3);
    }

    .pydeck-container {
        border-radius: 20px;
        overflow: hidden;
        margin-top: 1.5rem;
        box-shadow: 0 8px 32px rgba(0,0,0,0.1);
        border: 1px solid rgba(255,255,255,0.5);
    }
</style>
"""

JAVASCRIPT = """
<script>
    document.addEventListener('DOMContentLoaded', function() {
        const hero = document.querySelector('.tg-hero');
        if (!hero) return;

        hero.addEventListener('mousemove', function(e) {
            const rect = hero.getBoundingClientRect();
            const x = e.clientX - rect.left;
            const y = e.clientY - rect.top;
            const centerX = rect.width / 2;
            const centerY = rect.height / 2;
            const rotateX = (y - centerY) / centerY * -3;
            const rotateY = (x - centerX) / centerX * 3;
            hero.style.transform = 'perspective(1000px) rotateX(' + rotateX + 'deg) rotateY(' + rotateY + 'deg) translateZ(10px)';
        });

        hero.addEventListener('mouseleave', function() {
            hero.style.transform = 'perspective(1000px) rotateX(0deg) rotateY(0deg) translateZ(0px)';
        });
    });
</script>
"""

st.markdown(JAVASCRIPT, unsafe_allow_html=True)
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

INTEREST_OPTIONS = [
    "Adventure", "Beaches", "Nature", "Historical places", "Culture", "Food",
    "Shopping", "Nightlife", "Photography", "Spiritual places", "Wildlife",
    "Luxury", "Budget travel", "Family activities", "Hidden gems",
]
CURRENCY_OPTIONS = ["INR", "USD", "EUR", "GBP", "JPY"]
TRAVEL_STYLES = ["Budget", "Moderate", "Luxury"]
TRAVELER_TYPES = ["Solo", "Couple", "Family", "Friends"]
ACCOMMODATION_OPTIONS = ["Hostel", "Budget hotel", "3-star", "4-star", "5-star", "Homestay"]
FOOD_OPTIONS = ["No preference", "Vegetarian", "Non-vegetarian", "Vegan"]
PACE_OPTIONS = ["Relaxed", "Balanced", "Fast-paced"]

BADGE_CLASS_BY_KEY = {
    "within_budget": "tg-badge-green",
    "slightly_above_budget": "tg-badge-amber",
    "significantly_above_budget": "tg-badge-red",
}

# --------------------------------------------------------------------------
# Header + hero
# --------------------------------------------------------------------------

st.markdown(
    """
    <div class="tg-header">
        <div>
            <h1> AI Travel Planner ✈️</h1>
            <div class="tg-subtitle">Your AI-powered personalized travel planner</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

main_tab1, main_tab2 = st.tabs(["🏷️ Travel Offers", "✈️ AI Travel Planner"])

with main_tab1:
    components.html(render_offers_html(), height=850, scrolling=True)

with main_tab2:
    st.markdown(
        """
        <div class="tg-hero">
            <h2>Plan smarter. Travel better.</h2>
            <p>Tell Wanderly where you're going, your budget, how many days you have, and what you
            love doing — it'll build a personalized itinerary, hotel picks, packing list, and budget
            breakdown for you in seconds.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

if settings.demo_mode:
    st.markdown(
        """
        <div class="tg-demo-banner">
        ⚠️ <strong>Demo mode:</strong> no AI API key is configured, so plans are generated using
        realistic sample data instead of a live AI model. Set <code>GROQ_API_KEY</code> in
        your <code>.env</code> or Streamlit secrets to enable full AI-generated plans.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="three-container">', unsafe_allow_html=True)
    components.html(
        """
        <div id="three-container" style="width:100%; height:220px;"></div>
        <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
        <script>
            const container = document.getElementById('three-container');
            const scene = new THREE.Scene();
            scene.background = new THREE.Color(0x000000);
            scene.background = null;

            const camera = new THREE.PerspectiveCamera(45, container.clientWidth / container.clientHeight, 0.1, 1000);
            camera.position.z = 5;

            const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
            renderer.setSize(container.clientWidth, container.clientHeight);
            renderer.setPixelRatio(window.devicePixelRatio);
            container.appendChild(renderer.domElement);

            const geometry = new THREE.TorusKnotGeometry(1.2, 0.4, 128, 32);
            const material = new THREE.MeshPhongMaterial({
                color: 0x6C5CE7,
                emissive: 0x4A3FB5,
                specular: 0xffffff,
                shininess: 100,
                flatShading: false,
            });
            const torusKnot = new THREE.Mesh(geometry, material);
            scene.add(torusKnot);

            const pointLight = new THREE.PointLight(0xffffff, 1.2, 100);
            pointLight.position.set(5, 5, 5);
            scene.add(pointLight);

            const ambientLight = new THREE.AmbientLight(0x404040, 0.6);
            scene.add(ambientLight);

            function animate() {
                requestAnimationFrame(animate);
                torusKnot.rotation.x += 0.008;
                torusKnot.rotation.y += 0.012;
                renderer.render(scene, camera);
            }
            animate();

            window.addEventListener('resize', () => {
                camera.aspect = container.clientWidth / container.clientHeight;
                camera.updateProjectionMatrix();
                renderer.setSize(container.clientWidth, container.clientHeight);
            });
        </script>
        """,
        height=240,
    )
    st.markdown('</div>', unsafe_allow_html=True)

# --------------------------------------------------------------------------
# Trip configuration form
# --------------------------------------------------------------------------

st.markdown('<div class="tg-card">', unsafe_allow_html=True)
st.markdown("### 🧭 Trip Configuration")

col1, col2 = st.columns(2)
with col1:
    destination = st.text_input("Destination", placeholder="e.g. Goa, Manali, Paris, Japan")
    days = st.slider("Number of days", min_value=1, max_value=30, value=5)
    travel_style = st.selectbox("Travel style", TRAVEL_STYLES, index=1)
    traveler_type = st.selectbox("Traveler type", TRAVELER_TYPES, index=0)

with col2:
    budget_col, currency_col = st.columns([2, 1])
    with budget_col:
        budget = st.number_input("Total budget", min_value=0.0, step=1000.0, value=50000.0)
    with currency_col:
        currency = st.selectbox("Currency", CURRENCY_OPTIONS, index=0)
    accommodation_preference = st.selectbox("Accommodation preference", ACCOMMODATION_OPTIONS, index=2)
    food_preference = st.selectbox("Food preference", FOOD_OPTIONS, index=0)

pace = st.select_slider("Pace", options=PACE_OPTIONS, value="Balanced")

interests = st.multiselect("Interests", INTEREST_OPTIONS, default=["Nature", "Food"])
other_interest = st.text_input("Other interests (optional)", placeholder="e.g. street art, scuba diving")

st.markdown("</div>", unsafe_allow_html=True)

generate_col, reset_col = st.columns([1, 1])
generate_clicked = generate_col.button("✨ Generate My Travel Plan", use_container_width=True)
reset_clicked = reset_col.button("🗑️ Start New Trip", use_container_width=True)

if reset_clicked:
    st.session_state.pop(SESSION_PLAN_KEY, None)
    st.session_state.pop(SESSION_FORM_KEY, None)
    st.session_state.pop(SESSION_ERROR_KEY, None)
    st.rerun()

if not PYDECK_AVAILABLE:
    st.info("Install `pydeck` to see the interactive 3D flight map: `pip install pydeck`")
else:
    st.markdown('<div class="pydeck-container">', unsafe_allow_html=True)
    st.markdown("### 🌍 Explore 3D Flight Routes")
    flight_arc_data = [
        {
            "from": [72.8777, 19.0760],
            "to": [2.3522, 48.8566],
            "color": [108, 92, 231, 180],
        },
        {
            "from": [77.2090, 28.6139],
            "to": [-0.1276, 51.5074],
            "color": [251, 194, 235, 180],
        },
        {
            "from": [121.4737, 31.2304],
            "to": [139.6917, 35.6895],
            "color": [142, 237, 234, 180],
        },
    ]

    arc_layer = pdk.Layer(
        "ArcLayer",
        data=flight_arc_data,
        get_source_position="from",
        get_target_position="to",
        get_source_color="color",
        get_target_color="color",
        get_width=3,
        get_tilt=0.2,
        pickable=True,
    )

    view_state = pdk.ViewState(
        latitude=20,
        longitude=0,
        zoom=1.5,
        pitch=45,
        bearing=0,
    )

    r = pdk.Deck(
        layers=[arc_layer],
        initial_view_state=view_state,
        map_style="mapbox://styles/mapbox/light-v10",
        tooltip={"text": "Flight route"},
    )
    st.pydeck_chart(r, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

# --------------------------------------------------------------------------
# Generation flow
# --------------------------------------------------------------------------

if generate_clicked:
    form = TripFormInput(
        destination=destination,
        budget=budget,
        currency=currency,
        days=days,
        interests=interests,
        other_interest=other_interest,
        travel_style=travel_style,
        traveler_type=traveler_type,
        accommodation_preference=accommodation_preference,
        food_preference=food_preference,
        pace=pace,
    )

    cache_key = make_plan_cache_key(form)
    st.session_state.pop(SESSION_ERROR_KEY, None)

    if st.session_state.get(SESSION_FORM_KEY) == cache_key and SESSION_PLAN_KEY in st.session_state:
        st.info("Inputs haven't changed since your last plan — showing the existing plan below.")
    else:
        progress_placeholder = st.empty()
        try:
            stages = [
                "✈️ Wanderly is planning your adventure...",
                "🗺️ Building your itinerary...",
                "🏨 Finding suitable accommodation options...",
                "🎒 Preparing your packing list...",
                "💰 Calculating your estimated budget...",
            ]
            for stage in stages[:-1]:
                progress_placeholder.info(stage)
                time.sleep(0.35)
            progress_placeholder.info(stages[-1])

            result: PlanResult = generate_plan(form)

            progress_placeholder.success("✅ Your personalized travel plan is ready!")
            st.session_state[SESSION_PLAN_KEY] = result
            st.session_state[SESSION_FORM_KEY] = cache_key

        except TravelPlannerError as exc:
            progress_placeholder.empty()
            for err in exc.validation_result.errors:
                st.error(err)
            st.session_state[SESSION_ERROR_KEY] = "validation"

        except ai_engine.MissingAPIKeyError:
            progress_placeholder.empty()
            st.error(
                "No AI API key is configured, and demo mode failed to activate. "
                "Please set GROQ_API_KEY in your environment or Streamlit secrets."
            )

        except ai_engine.AITimeoutError:
            progress_placeholder.empty()
            st.error("The AI service took too long to respond. Please try again in a moment.")

        except ai_engine.AIRateLimitError:
            progress_placeholder.empty()
            st.error("The AI service is currently rate-limited. Please wait a moment and try again.")

        except ai_engine.AIResponseParsingError:
            progress_placeholder.empty()
            st.error(
                "Wanderly had trouble structuring your plan this time. Please try generating it again."
            )

        except ai_engine.AIRequestError as exc:
            progress_placeholder.empty()
            st.error(f"Something went wrong reaching the AI service. Please try again. ({exc})")

        except Exception:  # noqa: BLE001 - final safety net; never show raw traceback to the user
            progress_placeholder.empty()
            st.error("An unexpected error occurred while generating your plan. Please try again.")

# --------------------------------------------------------------------------
# Results dashboard
# --------------------------------------------------------------------------

result: PlanResult | None = st.session_state.get(SESSION_PLAN_KEY)

if result is not None:
    plan = result.plan
    analysis = result.budget_analysis

    if result.was_optimized:
        st.info("💡 Your original plan exceeded budget, so Wanderly automatically generated a revised, more budget-friendly version below.")

    tabs = st.tabs(["🗺️ Itinerary", "🏨 Hotels", "🎒 Packing List", "💰 Budget", "💡 Travel Tips"])

    with tabs[0]:
        st.markdown(f"**{plan.trip_summary.summary_text}**")
        for day in plan.itinerary:
            with st.expander(day.title, expanded=(day.day_number == 1)):
                for block in day.blocks:
                    st.markdown(f"**{block.time_of_day}** — {block.activity} @ *{block.location}*")
                    st.caption(f"⏱️ {block.duration} · 💵 approx. {block.approximate_cost}")
                    if block.notes:
                        st.caption(f"📝 {block.notes}")
                if day.suggested_restaurants:
                    st.markdown("🍽️ **Restaurants:** " + ", ".join(day.suggested_restaurants))
                if day.transportation_suggestions:
                    st.markdown("🚕 **Transport:** " + ", ".join(day.transportation_suggestions))
                if day.tips:
                    st.markdown("💡 **Tips:** " + "; ".join(day.tips))

    with tabs[1]:
        hotel_cols = st.columns(2)
        for idx, hotel in enumerate(plan.hotels):
            with hotel_cols[idx % 2]:
                st.markdown(f"**{hotel.name}**")
                st.caption(f"📍 {hotel.area} · 💵 {hotel.price_range}")
                st.write(hotel.why_recommended)
                st.caption(f"Best for: {hotel.suitable_for}")
                st.markdown("---")
        st.caption("ℹ️ Prices and availability are estimates only — please verify before booking.")

    with tabs[2]:
        for category in plan.packing_list:
            st.markdown(f"**{category.category}**")
            for item in category.items:
                st.checkbox(item, key=f"pack_{category.category}_{item}")

    with tabs[3]:
        badge_class = BADGE_CLASS_BY_KEY.get(analysis.status_key, "tg-badge-amber")
        m1, m2, m3 = st.columns(3)
        m1.metric("Total Estimated Cost", format_currency(analysis.total_cost, plan.budget.currency))
        m2.metric("Your Budget", format_currency(analysis.user_budget, plan.budget.currency))
        m3.metric("% of Budget Used", f"{analysis.percentage_of_budget:.1f}%")

        st.markdown(
            f'<span class="tg-status-badge {badge_class}">{plan.budget.budget_status}</span>',
            unsafe_allow_html=True,
        )
        st.markdown("#### Cost Breakdown")
        chart_data = {item.category: item.estimated_cost for item in plan.budget.line_items}
        st.bar_chart(chart_data)

        st.table(
            [
                {"Category": item.category, "Estimated Cost": format_currency(item.estimated_cost, plan.budget.currency)}
                for item in plan.budget.line_items
            ]
        )

        if plan.budget.optimization_tips:
            st.markdown("#### 💡 How to Reduce Cost")
            for tip in plan.budget.optimization_tips:
                st.markdown(f"- {tip}")

    with tabs[4]:
        for tip in plan.tips:
            st.markdown(f"- {tip}")
        st.caption(
            "Wanderly is an AI planning assistant, not a booking service. Prices, availability, "
            "and travel information can change — please verify important details before booking."
        )

    st.markdown("### ")
    dl_col, regen_col = st.columns([1, 1])
    dl_col.download_button(
        "⬇️ Download Plan (Markdown)",
        data=plan_to_markdown(plan),
        file_name=f"Wanderly_{plan.trip_summary.destination.replace(' ', '_').lower()}_plan.md",
        mime="text/markdown",
        use_container_width=True,
    )
    if regen_col.button("🔄 Regenerate Plan", use_container_width=True):
        st.session_state.pop(SESSION_FORM_KEY, None)
        st.session_state.pop(SESSION_PLAN_KEY, None)
        st.rerun()
