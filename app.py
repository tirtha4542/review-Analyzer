"""
Streamlit UI for the /analyze FastAPI review-analysis endpoint — batch mode.

Paste multiple reviews (one per line), and it calls the API once per review,
then shows a sentiment breakdown (% positive/negative/neutral) and a table
of score/label/theme per review.

Run the API first:
    fastapi run test.py

Then run this UI:
    streamlit run review_analyzer_ui.py
"""

import json
import requests
import pandas as pd
import streamlit as st

from database import init_db, save_result, load_history, clear_history

st.set_page_config(page_title="Review Analyzer", page_icon="📝", layout="wide")

init_db()

API_URL_DEFAULT = "http://127.0.0.1:8000/analyze"

st.markdown("""
<style>
    .hero {
        padding: 1.8rem 2rem;
        border-radius: 16px;
        background: linear-gradient(135deg, #0ea5e9 0%, #6366f1 100%);
        margin-bottom: 1.4rem;
    }
    .hero h1 { color: white; font-size: 1.7rem; margin-bottom: 0.2rem; }
    .hero p { color: rgba(255,255,255,0.9); margin: 0; }
    .metric-card {
        background: rgba(127,127,127,0.08);
        border: 1px solid rgba(127,127,127,0.18);
        border-radius: 12px;
        padding: 1rem 1.2rem;
        text-align: center;
    }
    .metric-card .value { font-size: 1.9rem; font-weight: 700; }
    .metric-card .label { font-size: 0.8rem; opacity: 0.7; text-transform: uppercase; letter-spacing: 0.04em; }
    .metric-positive .value { color: #22c55e; }
    .metric-negative .value { color: #ef4444; }
    .metric-neutral  .value { color: #eab308; }
    .badge {
        display: inline-block;
        padding: 0.15rem 0.6rem;
        border-radius: 999px;
        font-weight: 700;
        font-size: 0.82rem;
    }
    .badge-positive { background: rgba(34,197,94,0.18); color: #22c55e; }
    .badge-negative { background: rgba(239,68,68,0.18); color: #ef4444; }
    .badge-neutral  { background: rgba(234,179,8,0.18); color: #eab308; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
    <h1>📝 Review Analyzer</h1>
    <p>Paste multiple reviews (one per line) and get a sentiment breakdown plus a per-review table — powered by your Mistral-backed FastAPI service.</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.subheader("⚙️ Settings")
    api_url = st.text_input("API endpoint", value=API_URL_DEFAULT)
    st.caption("Change this if your FastAPI server runs on a different host/port.")

reviews_input = st.text_area(
    "Reviews (one per line)",
    height=200,
    placeholder=(
        "The food arrived cold again, the service really needs to improve.\n"
        "Delivery was super fast and the packaging was great!\n"
        "Price is a bit high for the portion size.\n"
        "Average experience, nothing special either way."
    ),
    label_visibility="collapsed",
)

analyze_clicked = st.button(
    "🔍 Analyze all reviews",
    type="primary",
    use_container_width=True,
    disabled=not reviews_input.strip(),
)

tab_current, tab_history = st.tabs(["📊 Current batch", "🗂️ Saved history"])


def badge_html(label: str) -> str:
    label = (label or "unknown").lower()
    cls = "badge-positive" if "pos" in label else "badge-negative" if "neg" in label else "badge-neutral"
    return f'<span class="badge {cls}">{label.title()}</span>'


def analyze_one(api_url: str, text: str) -> dict:
    try:
        resp = requests.post(api_url, json={"text": text}, timeout=30)
        if resp.status_code != 200:
            return {"label": "error", "score": None, "theme": None, "error": f"HTTP {resp.status_code}: {resp.text[:120]}"}
        data = resp.json()
        data["error"] = None
        return data
    except requests.exceptions.ConnectionError:
        return {"label": "error", "score": None, "theme": None, "error": "Could not connect to API"}
    except requests.exceptions.Timeout:
        return {"label": "error", "score": None, "theme": None, "error": "Request timed out"}
    except Exception as e:
        return {"label": "error", "score": None, "theme": None, "error": str(e)}


if analyze_clicked:
    reviews = [line.strip() for line in reviews_input.split("\n") if line.strip()]

    rows = []
    progress = st.progress(0.0, text=f"Analyzing 0/{len(reviews)}…")
    for i, review_text in enumerate(reviews):
        result = analyze_one(api_url, review_text)
        rows.append({
            "review": review_text,
            "label": result.get("label"),
            "score": result.get("score"),
            "theme": result.get("theme"),
            "error": result.get("error"),
        })
        progress.progress((i + 1) / len(reviews), text=f"Analyzing {i + 1}/{len(reviews)}…")
    progress.empty()

    df = pd.DataFrame(rows)
    st.session_state["last_results"] = df

    # Persist this batch to the database (skip rows that errored out)
    ok_rows = [r for r in rows if r.get("error") is None]
    if ok_rows:
        save_result(ok_rows)
        st.toast(f"Saved {len(ok_rows)} review(s) to the database.", icon="💾")

if "last_results" in st.session_state:
    df = st.session_state["last_results"]
    total = len(df)
    ok_df = df[df["label"] != "error"]
    n_errors = total - len(ok_df)

    counts = ok_df["label"].str.lower().value_counts()
    pos_pct = round(100 * counts.get("positive", 0) / max(len(ok_df), 1), 1)
    neg_pct = round(100 * counts.get("negative", 0) / max(len(ok_df), 1), 1)
    neu_pct = round(100 * counts.get("neutral", 0) / max(len(ok_df), 1), 1)
    avg_score = round(ok_df["score"].dropna().astype(float).mean(), 2) if ok_df["score"].notna().any() else "—"

    with tab_current:
        st.subheader(f"Summary ({total} review{'s' if total != 1 else ''})")
        m1, m2, m3, m4 = st.columns(4)
        with m1:
            st.markdown(f'<div class="metric-card metric-positive"><div class="value">{pos_pct}%</div><div class="label">Positive</div></div>', unsafe_allow_html=True)
        with m2:
            st.markdown(f'<div class="metric-card metric-negative"><div class="value">{neg_pct}%</div><div class="label">Negative</div></div>', unsafe_allow_html=True)
        with m3:
            st.markdown(f'<div class="metric-card metric-neutral"><div class="value">{neu_pct}%</div><div class="label">Neutral</div></div>', unsafe_allow_html=True)
        with m4:
            st.markdown(f'<div class="metric-card"><div class="value">{avg_score}</div><div class="label">Avg. score</div></div>', unsafe_allow_html=True)

        if n_errors:
            st.warning(f"{n_errors} review(s) failed to analyze — see the '⚠️ error' column in the table below.")

        if len(counts):
            st.bar_chart(counts)

        st.divider()
        st.subheader("Per-review results")

        display_df = df.copy()
        display_df["label"] = display_df["label"].apply(lambda l: (l or "—").title())
        display_df = display_df.rename(columns={
            "review": "Review", "label": "Label", "score": "Score", "theme": "Theme", "error": "⚠️ Error",
        })
        if display_df["⚠️ Error"].isna().all():
            display_df = display_df.drop(columns=["⚠️ Error"])

        st.dataframe(display_df, use_container_width=True, hide_index=True)

        st.download_button(
            "⬇️ Download this batch (.csv)",
            data=df.to_csv(index=False),
            file_name="review_analysis.csv",
            mime="text/csv",
        )
else:
    with tab_current:
        st.info("👆 Paste one or more reviews above (one per line) and click **Analyze all reviews**.")

with tab_history:
    history_rows = load_history()
    if not history_rows:
        st.info("No saved reviews yet. Analyze a batch to start building history.")
    else:
        hist_df = pd.DataFrame(history_rows, columns=["review", "label", "score", "theme"])
        st.subheader(f"All saved reviews ({len(hist_df)})")

        hist_counts = hist_df["label"].str.lower().value_counts()
        if len(hist_counts):
            st.bar_chart(hist_counts)

        display_hist = hist_df.rename(columns={
            "review": "Review", "label": "Label", "score": "Score", "theme": "Theme",
        })
        display_hist["Label"] = display_hist["Label"].apply(lambda l: (l or "—").title())
        st.dataframe(display_hist, use_container_width=True, hide_index=True)

        col_a, col_b = st.columns(2)
        with col_a:
            st.download_button(
                "⬇️ Download full history (.csv)",
                data=hist_df.to_csv(index=False),
                file_name="review_history.csv",
                mime="text/csv",
                use_container_width=True,
            )
        with col_b:
            if st.button("🗑️ Clear all saved history", use_container_width=True):
                clear_history()
                st.rerun()