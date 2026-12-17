import os
from datetime import datetime

import joblib
import pandas as pd
import streamlit as st

from features import extract_features

st.set_page_config(page_title="Phishing Website Detector", page_icon="🛡️", layout="wide")

# ---------- Styling ----------
st.markdown("""
<style>
.hero {padding: 1.5rem 1.8rem; border-radius: 14px;
       background: linear-gradient(135deg, #1f6feb 0%, #6f42c1 100%); color: white; margin-bottom: 1rem;}
.hero h1 {margin: 0; font-size: 2rem;}
.hero p {margin: .3rem 0 0 0; opacity: .9;}
.result-box {padding: 1.2rem 1.4rem; border-radius: 12px; margin-top: .8rem; font-size: 1.15rem;}
.safe {background: #12361f; border: 1px solid #2ea043;}
.danger {background: #3d1418; border: 1px solid #f85149;}
.warn {background: #3b2f10; border: 1px solid #d29922;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <h1>🛡️ Phishing Website Detector</h1>
  <p>Check a URL using Machine Learning and find out whether it is safe or phishing.</p>
</div>
""", unsafe_allow_html=True)

# ---------- Model load (demo mode if no model yet) ----------
@st.cache_resource
def load_model():
    if os.path.exists("model.pkl"):
        return joblib.load("model.pkl")
    return None

bundle = load_model()
DEMO_MODE = bundle is None


def predict(url: str):
    """Returns (is_phishing, risk_probability, features_df)."""
    feats = pd.DataFrame([extract_features(url)])
    if not DEMO_MODE:
        X = feats[bundle["columns"]]
        prob = float(bundle["model"].predict_proba(X)[0][1])
    else:
        # Demo: simple rule-based score (only to showcase the UI)
        f = feats.iloc[0]
        score = (0.30 * f.has_ip + 0.20 * f.has_suspicious_word + 0.15 * (f.num_at > 0)
                 + 0.10 * (f.num_hyphens > 2) + 0.10 * (f.url_length > 75)
                 + 0.10 * (f.num_subdomains > 2) + 0.05 * (1 - f.is_https))
        prob = float(min(score, 0.99))
    return prob >= 0.5, prob, feats


def show_result(prob: float):
    pct = int(prob * 100)
    if prob >= 0.7:
        st.markdown(f'<div class="result-box danger">⚠️ This looks like a <b>phishing</b> website. Risk: <b>{pct}%</b></div>', unsafe_allow_html=True)
    elif prob >= 0.4:
        st.markdown(f'<div class="result-box warn">🟡 This website looks <b>suspicious</b>. Be careful. Risk: <b>{pct}%</b></div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="result-box safe">✅ This website looks <b>safe</b>. Risk: <b>{pct}%</b></div>', unsafe_allow_html=True)
    st.progress(min(max(prob, 0.0), 1.0))


# ---------- Sidebar ----------
with st.sidebar:
    st.header("ℹ️ Project Info")
    st.write("**Phishing Website Detection**")
    st.write("Superior University, Lahore")
    st.divider()
    if DEMO_MODE:
        st.warning("Demo mode: the model has not been trained yet. Results are samples only.")
    else:
        st.success("Trained ML model loaded ✅")
    st.divider()
    st.caption("Tip: Only the URL text is analysed. The website is never opened.")

if "history" not in st.session_state:
    st.session_state.history = []

tab1, tab2, tab3, tab4 = st.tabs(["🔍 URL Check", "📂 Bulk Check (CSV)", "🕘 History", "📖 About"])

# ---------- Tab 1: single URL ----------
with tab1:
    url = st.text_input("Enter a URL", placeholder="https://example.com/login")
    c1, c2 = st.columns([1, 5])
    check = c1.button("Check", type="primary")

    st.caption("Try an example:")
    ex1, ex2 = st.columns(2)
    if ex1.button("https://www.google.com"):
        url, check = "https://www.google.com", True
    if ex2.button("http://192.168.10.5/paypal-verify-login@secure.xyz"):
        url, check = "http://192.168.10.5/paypal-verify-login@secure.xyz", True

    if check:
        if not url.strip():
            st.warning("Please enter a URL first.")
        else:
            is_ph, prob, feats = predict(url)
            show_result(prob)
            st.session_state.history.append({
                "Time": datetime.now().strftime("%H:%M:%S"),
                "URL": url,
                "Result": "Phishing" if is_ph else "Safe",
                "Risk %": round(prob * 100, 1),
            })
            with st.expander("View URL features"):
                st.dataframe(feats.T.rename(columns={0: "Value"}), use_container_width=True)

# ---------- Tab 2: bulk ----------
with tab2:
    st.write("Upload a CSV file that has a column named **`url`**.")
    file = st.file_uploader("CSV file", type=["csv"])
    if file is not None:
        df = pd.read_csv(file)
        if "url" not in df.columns:
            st.error("The CSV must contain a 'url' column.")
        else:
            rows = []
            for u in df["url"].astype(str).head(500):
                is_ph, prob, _ = predict(u)
                rows.append({"url": u, "result": "Phishing" if is_ph else "Safe", "risk_%": round(prob * 100, 1)})
            out = pd.DataFrame(rows)
            st.dataframe(out, use_container_width=True)
            m1, m2 = st.columns(2)
            m1.metric("Total URLs", len(out))
            m2.metric("Phishing found", int((out["result"] == "Phishing").sum()))
            st.download_button("Download results", out.to_csv(index=False), "results.csv", "text/csv")

# ---------- Tab 3: history ----------
with tab3:
    if st.session_state.history:
        st.dataframe(pd.DataFrame(st.session_state.history), use_container_width=True)
        if st.button("Clear history"):
            st.session_state.history = []
            st.rerun()
    else:
        st.info("No URLs have been checked yet.")

# ---------- Tab 4: about ----------
with tab4:
    st.subheader("How does this system work?")
    st.markdown("""
1. The user enters a URL.
2. The system extracts features from the URL (length, dots, hyphens, IP address, suspicious words, HTTPS, etc.).
3. A trained Machine Learning model (Random Forest) makes a prediction from these features.
4. The result is shown as **Safe** or **Phishing**, along with a risk percentage.
    """)
    st.subheader("Technologies")
    st.markdown("Python, Pandas, Scikit-learn, Streamlit, GitHub")
    