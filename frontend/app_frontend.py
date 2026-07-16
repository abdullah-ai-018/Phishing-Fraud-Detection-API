import json
import requests
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import time
from datetime import datetime
from PIL import Image
import io
import base64
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph

# ========================
# Page Config
# ========================
st.set_page_config(
    page_title="Enterprise AI Fraud Detection",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ========================
# Session State
# ========================
if 'active_tab' not in st.session_state:
    st.session_state.active_tab = 'Text Analysis'

if "history" not in st.session_state:
    st.session_state.history = []

if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = False

# ========================
# Backend URL (Configurable)
# ========================
backend_url = st.sidebar.text_input(
    "🔗 Backend URL",
    "http://localhost:8000"
)

# ========================
# Helper Functions
# ========================
def call_api(endpoint, files=None, data=None):
    """Call the backend API with timeout"""
    try:
        if files:
            response = requests.post(
                f"{backend_url}{endpoint}",
                files=files,
                data=data,
                timeout=60
            )
        else:
            response = requests.post(
                f"{backend_url}{endpoint}",
                json=data,
                timeout=60
            )
        
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"API Error: {response.status_code}")
            return None
    except requests.exceptions.Timeout:
        st.error("⏰ Request timed out. Please try again.")
        return None
    except requests.exceptions.ConnectionError:
        st.error("🔴 Cannot connect to backend. Is it running?")
        return None
    except Exception as e:
        st.error(f"Connection Error: {e}")
        return None

def risk_color(level):
    """Return color based on risk level"""
    if level == "CRITICAL":
        return "#8B0000"
    if level == "HIGH":
        return "#d90429"
    if level == "MEDIUM":
        return "#f77f00"
    return "#2a9d8f"

def draw_gauge(score):
    """Draw a circular gauge chart"""
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=score,
            number={'suffix': '%'},
            title={'text': 'Risk Score'},
            gauge={
                'axis': {'range': [0, 100]},
                'bar': {'color': 'darkred'},
                'steps': [
                    {'range': [0, 30], 'color': '#b7efc5'},
                    {'range': [30, 60], 'color': '#ffe066'},
                    {'range': [60, 80], 'color': '#ff922b'},
                    {'range': [80, 100], 'color': '#ff4d6d'}
                ]
            }
        )
    )
    fig.update_layout(
        height=320,
        margin=dict(l=10, r=10, t=30, b=10)
    )
    return fig

def threat_card(title, value, color):
    """Create a professional threat card"""
    st.markdown(f"""
    <div style="
        background:white;
        padding:18px;
        border-left:8px solid {color};
        border-radius:12px;
        box-shadow:0 4px 12px rgba(0,0,0,.1);
        margin-bottom:15px;
    ">
        <h4 style="margin:0;color:{color};">
            {title}
        </h4>
        <h2 style="margin-top:10px;">
            {value}
        </h2>
    </div>
    """, unsafe_allow_html=True)

def generate_pdf(data):
    """Generate PDF report"""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer)
    styles = getSampleStyleSheet()
    story = []
    
    story.append(
        Paragraph(
            "<b>Enterprise AI Fraud Detection Report</b>",
            styles["Heading1"]
        )
    )
    story.append(
        Paragraph(
            f"<b>Report Generated:</b> {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}",
            styles["BodyText"]
        )
    )
    story.append(Paragraph("<br/>", styles["BodyText"]))
    
    story.append(
        Paragraph(
            f"<b>Language:</b> {data.get('language', 'Unknown')}",
            styles["BodyText"]
        )
    )
    story.append(
        Paragraph(
            f"<b>Risk Score:</b> {data.get('risk_score', 0)}%",
            styles["BodyText"]
        )
    )
    story.append(
        Paragraph(
            f"<b>Risk Level:</b> {data.get('risk_level', 'LOW')}",
            styles["BodyText"]
        )
    )
    story.append(
        Paragraph(
            f"<b>Recommendation:</b> {data.get('recommended_action', 'ALLOW')}",
            styles["BodyText"]
        )
    )
    story.append(Paragraph("<br/>", styles["BodyText"]))
    
    story.append(
        Paragraph(
            f"<b>Explanation:</b><br/>{data.get('explanation', 'No explanation available')}",
            styles["BodyText"]
        )
    )
    
    # Keywords
    keywords = data.get("detected_keywords", [])
    if keywords:
        story.append(Paragraph("<br/><b>Detected Keywords:</b>", styles["BodyText"]))
        for kw in keywords:
            story.append(Paragraph(f"• {kw}", styles["BodyText"]))
    
    # Patterns
    patterns = data.get("detected_patterns", {})
    if patterns:
        story.append(Paragraph("<br/><b>Detected Patterns:</b>", styles["BodyText"]))
        for key in patterns.keys():
            story.append(Paragraph(f"• {key}", styles["BodyText"]))
    
    doc.build(story)
    buffer.seek(0)
    return buffer

def display_analysis_results(data):
    """Display analysis results with consistent UI"""
    if not data:
        return
    
    analysis_time = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
    
    # Save to history
    st.session_state.history.insert(0, {
        "time": analysis_time,
        "risk": data.get("risk_level"),
        "score": data.get("risk_score"),
        "action": data.get("recommended_action")
    })
    st.session_state.history = st.session_state.history[:20]
    
    risk_score = data.get("risk_score", 0)
    risk_level = data.get("risk_level", "LOW")
    recommend = data.get("recommended_action", "ALLOW")
    language = data.get("language", "Unknown")
    color = risk_color(risk_level)
    
    # Metrics Row
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Language</div>
            <div class="metric-value">{language}</div>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Risk Score</div>
            <div class="metric-value" style="color:{color}">{risk_score}%</div>
        </div>
        """, unsafe_allow_html=True)
    with c3:
        st.markdown(f"""
        <div class="metric-card high-card">
            <div class="metric-title">Threat Level</div>
            <div class="metric-value" style="color:{color}">{risk_level}</div>
        </div>
        """, unsafe_allow_html=True)
    with c4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Recommendation</div>
            <div class="metric-value" style="color:{color}">{recommend}</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Gauge
    st.plotly_chart(draw_gauge(risk_score), use_container_width=True)
    
    # Progress Bar
    st.progress(risk_score / 100)
    
    # Fraud Confidence
    confidence = 100 - risk_score
    st.markdown(f"""
    <div class="card">
        <h4>🛡️ Fraud Confidence</h4>
        <div style="font-size: 24px; font-weight: 700; color: {color if risk_score > 50 else '#2a9d8f'}">
            {confidence}%
        </div>
        <div style="font-size: 14px; color: #666;">
            {'⚠️ High risk of fraud detected' if risk_score > 50 else '✅ Low risk of fraud'}
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Threat Summary
    st.markdown("## 🚨 Threat Summary")
    col1, col2, col3 = st.columns(3)
    with col1:
        threat_card("Risk Level", risk_level, color)
    with col2:
        threat_card("Risk Score", f"{risk_score}%", "#1565c0")
    with col3:
        threat_card("Recommendation", recommend, "#6a1b9a")
    
    # AI Recommendation Card
    st.markdown("## 💡 AI Recommendations")
    recommendations = []
    if "OTP" in str(data.get("detected_keywords", [])):
        recommendations.append("🚫 Do not share OTP with anyone")
    if "CNIC" in str(data.get("detected_keywords", [])):
        recommendations.append("🆔 Verify identity before sharing CNIC")
    if "PASSWORD" in str(data.get("detected_keywords", [])):
        recommendations.append("🔒 Never share passwords via text/email")
    if "URGENT" in str(data.get("detected_keywords", [])) or "IMMEDIATELY" in str(data.get("detected_keywords", [])):
        recommendations.append("⚠️ Be cautious of urgency tactics - verify independently")
    if "URL" in data.get("detected_patterns", {}):
        recommendations.append("🔗 Verify website URL before clicking")
    
    if recommendations:
        for rec in recommendations:
            st.warning(rec)
    else:
        st.success("✅ No specific recommendations required")
    
    # Threat Indicators
    st.markdown("## 🚨 Threat Indicators")
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🔴 Detected Keywords")
        keywords = data.get("detected_keywords", [])
        if keywords:
            html = ""
            for item in keywords:
                html += f'<span class="keyword-box">{item.upper()}</span> '
            st.markdown(html, unsafe_allow_html=True)
        else:
            st.success("✅ No suspicious indicators were detected.")
    
    with col2:
        st.markdown("### 🔵 Detected Patterns")
        patterns = data.get("detected_patterns", {})
        if patterns:
            html = ""
            for key in patterns.keys():
                html += f'<span class="pattern-box">{key}</span> '
            st.markdown(html, unsafe_allow_html=True)
        else:
            st.success("✅ No suspicious indicators were detected.")
    
    # Company Detection (for OCR)
    if data.get("company_detected"):
        st.markdown("## 🏢 Company Detection")
        companies = data.get("company_detected", [])
        for company in companies:
            st.warning(f"⚠️ {company} detected - Verify authenticity")
    
    # Threat Categories
    st.markdown("## 🛡️ Threat Categories")
    threats = []
    keywords_lower = [x.lower() for x in data.get("detected_keywords", [])]
    patterns = data.get("detected_patterns", {})
    
    if "otp" in keywords_lower:
        threats.append("OTP Scam")
    if "cnic" in keywords_lower:
        threats.append("Identity Theft")
    if "password" in keywords_lower:
        threats.append("Credential Theft")
    if "urgent" in keywords_lower or "immediately" in keywords_lower:
        threats.append("Social Engineering")
    if "URL" in patterns:
        threats.append("Phishing URL")
    if "EMAIL" in patterns:
        threats.append("Email Phishing")
    if "PHONE" in patterns:
        threats.append("Phone Scam")
    
    if threats:
        for t in threats:
            st.error("🚨 " + t)
    else:
        st.success("✅ No major threat category detected.")
    
    # AI Explanation
    st.markdown("## 📝 AI Explanation")
    st.markdown(f"""
    <div class="card">
        <b>Risk Level :</b> {risk_level}<br><br>
        <b>Recommendation :</b> {recommend}<br><br>
        <b>Explanation :</b><br>
        {data.get("explanation", "No explanation available")}
    </div>
    """, unsafe_allow_html=True)
    
    # Analysis Pipeline
    st.markdown("## ⚙ Analysis Pipeline")
    pipeline_stages = [
        "Input Processing",
        "Language Detection",
        "Translation",
        "AI Classification",
        "NER",
        "Regex Detection",
        "Risk Engine",
        "Recommendation"
    ]
    pipeline = pd.DataFrame({
        "Stage": pipeline_stages,
        "Status": ["Completed"] * (len(pipeline_stages) - 1) + [recommend]
    })
    st.dataframe(pipeline, use_container_width=True, hide_index=True)
    
    # Timeline
    timeline = pd.DataFrame({
        "Step": pipeline_stages,
        "Status": [1] * len(pipeline_stages)
    })
    fig = px.line(timeline, x="Step", y="Status", markers=True)
    fig.update_yaxes(visible=False)
    fig.update_layout(
        title="Analysis Timeline",
        height=200,
        showlegend=False
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # URL Reputation
    if data.get("urls"):
        st.markdown("## 🌐 URL Reputation")
        for u in data["urls"]:
            st.markdown(f"""
            <div class="card">
                <b>URL</b><br>
                {u['url']}
                <br><br>
                <b>Normalized</b><br>
                {u['normalized']}
            </div>
            """, unsafe_allow_html=True)
    
    # Sensitive Information
    if data.get("detected_patterns"):
        st.markdown("## 🔐 Sensitive Information")
        cols = st.columns(len(data["detected_patterns"]))
        for i, key in enumerate(data["detected_patterns"].keys()):
            cols[i].metric(
                key,
                len(data["detected_patterns"][key])
            )
    
    # Analysis Overview
    st.markdown("## 📊 Analysis Overview")
    overview = pd.DataFrame({
        "Field": [
            "Language",
            "Risk Score",
            "Risk Level",
            "Recommendation",
            "Time"
        ],
        "Value": [
            language,
            str(risk_score) + "%",
            risk_level,
            recommend,
            analysis_time
        ]
    })
    st.dataframe(overview, use_container_width=True, hide_index=True)
    
    # Threat Distribution Pie Chart
    fig = px.pie(
        values=[
            len(data.get("detected_keywords", [])),
            len(data.get("detected_patterns", {}))
        ],
        names=[
            "Keywords",
            "Patterns"
        ],
        title="Threat Distribution"
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Download Options
    st.markdown("## 📥 Download Reports")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # PDF
        pdf = generate_pdf(data)
        st.download_button(
            "📄 Download PDF Report",
            pdf,
            file_name=f"Fraud_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
            mime="application/pdf",
            use_container_width=True
        )
    
    with col2:
        # CSV
        csv = overview.to_csv(index=False)
        st.download_button(
            "📥 Download CSV",
            data=csv,
            file_name=f"analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
            use_container_width=True
        )
    
    with col3:
        # JSON
        st.download_button(
            "⬇️ Download JSON",
            data=json.dumps(data, indent=4),
            file_name=f"analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json",
            use_container_width=True
        )
    
    # Recent Analysis
    st.markdown("## 📜 Recent Analysis")
    if st.session_state.history:
        df = pd.DataFrame(st.session_state.history)
        st.dataframe(df, use_container_width=True, hide_index=True)
        
        # History Analytics
        if len(st.session_state.history) > 1:
            fig = px.histogram(
                df,
                x="risk",
                title="Threat History Distribution",
                color="risk"
            )
            st.plotly_chart(fig, use_container_width=True)

# ========================
# CSS Styling
# ========================
st.markdown("""
<style>
    /* Main Title */
    .main-title {
        font-size: 36px;
        font-weight: 700;
        color: #2B6D87;
        margin-bottom: 5px;
    }
    
    .main-subtitle {
        font-size: 16px;
        color: #666;
        margin-bottom: 20px;
    }
    
    /* Live Clock */
    .live-clock {
        font-size: 14px;
        color: #666;
        text-align: right;
        padding: 10px;
    }
    
    /* Cards */
    .card {
        background: #ffffff;
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.08);
        margin-bottom: 15px;
    }
    
    .metric-card {
        background: #ffffff;
        border-radius: 15px;
        padding: 18px;
        box-shadow: 0 6px 18px rgba(0,0,0,.08);
        text-align: center;
        border-top: 5px solid #2B6D87;
        margin-bottom: 15px;
        transition: all 0.3s ease;
    }
    
    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(0,0,0,.12);
    }
    
    .metric-title {
        font-size: 14px;
        color: #666;
    }
    
    .metric-value {
        font-size: 30px;
        font-weight: 700;
        color: #2B6D87;
    }
    
    .high-card {
        border-top: 5px solid #d90429;
    }
    
    .medium-card {
        border-top: 5px solid #f77f00;
    }
    
    .low-card {
        border-top: 5px solid #2a9d8f;
    }
    
    /* Keyword & Pattern Boxes */
    .keyword-box {
        display: inline-block;
        padding: 7px 12px;
        margin: 4px;
        background: #ffe5e5;
        color: #b00020;
        border-radius: 20px;
        font-weight: 600;
        animation: pulse 2s infinite;
    }
    
    .pattern-box {
        display: inline-block;
        padding: 7px 12px;
        margin: 4px;
        background: #e6f4ff;
        color: #1565c0;
        border-radius: 20px;
        font-weight: 600;
        animation: pulse 2s infinite;
    }
    
    @keyframes pulse {
        0% { transform: scale(1); }
        50% { transform: scale(1.02); }
        100% { transform: scale(1); }
    }
    
    /* Dark Theme */
    body {
        transition: 0.4s;
    }
    
    /* Custom Scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: #f1f1f1;
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: #2B6D87;
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: #1a4d61;
    }
</style>
""", unsafe_allow_html=True)

# Dark Mode
if st.session_state.dark_mode:
    st.markdown("""
    <style>
        .main {
            background: #111827;
            color: white;
        }
        .card {
            background: #1f2937;
            color: white;
        }
        .metric-card {
            background: #1f2937;
            color: white;
        }
        .metric-title {
            color: #9ca3af;
        }
        .metric-value {
            color: #60a5fa;
        }
        .main-title {
            color: #60a5fa;
        }
        .main-subtitle {
            color: #9ca3af;
        }
        ::-webkit-scrollbar-track {
            background: #1f2937;
        }
        ::-webkit-scrollbar-thumb {
            background: #60a5fa;
        }
    </style>
    """, unsafe_allow_html=True)

# ========================
# Live Clock
# ========================
st.markdown(f"""
<div class="live-clock">
    🕐 {datetime.now().strftime('%I:%M:%S %p')} | 📅 {datetime.now().strftime('%B %d, %Y')}
</div>
""", unsafe_allow_html=True)

# ========================
# Sidebar
# ========================
with st.sidebar:
    st.image("https://img.icons8.com/color/96/000000/security-checked--v2.png", width=80)
    st.markdown("## 🛡️ Navigation")
    
    tab = st.radio(
        "Select Analysis Type",
        ["📝 Text Analysis", "🖼️ Image OCR", "🎤 Audio STT"],
        index=0
    )
    st.session_state.active_tab = tab
    
    st.markdown("---")
    
    st.markdown("### 🎨 Appearance")
    dark = st.toggle(
        "🌙 Dark Mode",
        value=st.session_state.dark_mode
    )
    st.session_state.dark_mode = dark
    
    st.markdown("---")
    
    st.markdown("### 🟢 Backend Status")
    try:
        r = requests.get(
            backend_url.rstrip("/") + "/",
            timeout=2
        )
        latency = r.elapsed.total_seconds() * 1000
        if r.status_code == 200:
            st.success(f"🟢 Online ({latency:.0f} ms)")
        else:
            st.error("🔴 Offline")
    except Exception:
        st.error("🔴 Offline")
    
    st.markdown("---")
    
    st.markdown("### 📊 Statistics")
    total_analyses = len(st.session_state.history)
    st.metric("Total Analyses", total_analyses)
    
    if total_analyses > 0:
        df = pd.DataFrame(st.session_state.history)
        high_risk = len(df[df["risk"].isin(["HIGH", "CRITICAL"])])
        st.metric("High Risk Detected", high_risk)
    
    st.markdown("---")
    
    st.markdown("### ℹ️ About")
    st.info("""
    **Enterprise AI Fraud Detection**
    
    ✔ Text Analysis
    ✔ Image OCR
    ✔ Audio STT
    ✔ Multi Language
    ✔ Fraud Rules
    ✔ Regex Detection
    ✔ Risk Engine
    ✔ URL Analysis
    ✔ Auto Redaction
    ✔ PDF Reports
    ✔ JSON Export
    """)

# ========================
# Main Content
# ========================

# Header
st.markdown("""
<div style="text-align: center;">
    <h1 class="main-title">🛡️ Enterprise AI Fraud Detection</h1>
    <p class="main-subtitle">
        Real-Time Multi-Language Detection • OCR • Speech AI • NLP • Risk Engine
    </p>
</div>
""", unsafe_allow_html=True)

# Top Metrics
c1, c2, c3, c4 = st.columns(4)
with c1:
    st.metric("🧠 AI Engine", "Online")
with c2:
    st.metric("⚡ Threat Rules", "300+")
with c3:
    st.metric("🌍 Languages", "100+")
with c4:
    total = len(st.session_state.history)
    if total:
        history_df = pd.DataFrame(st.session_state.history)
        high = len(history_df[history_df["risk"].isin(["HIGH", "CRITICAL"])])
        safe = total - high
        st.metric("✅ Safe Messages", safe)
    else:
        st.metric("✅ Safe Messages", "0")

st.markdown("---")

# ========================
# Text Analysis Tab
# ========================
if st.session_state.active_tab == "📝 Text Analysis":
    st.markdown("## 📝 Text Analysis")
    
    text_input = st.text_area(
        "Enter text to analyze",
        placeholder="Paste suspicious text, email, or message here...",
        height=150
    )
    
    if st.button("🔍 Analyze Text", type="primary", use_container_width=True):
        if text_input:
            data = call_api(
                "/analyze_text",
                data={"text": text_input}
            )
            display_analysis_results(data)
        else:
            st.warning("Please enter some text to analyze.")

# ========================
# Image OCR Tab
# ========================
elif st.session_state.active_tab == "🖼️ Image OCR":
    st.markdown("## 🖼️ Image OCR Analysis")
    st.info("Upload an image containing text for OCR analysis")
    
    uploaded_img = st.file_uploader(
        "Choose an image...",
        type=["png", "jpg", "jpeg", "bmp", "webp", "tiff"]
    )
    
    if uploaded_img:
        image = Image.open(uploaded_img)
        image.thumbnail((700, 700))
        st.image(image, caption="📸 Uploaded Image", use_container_width=True)
        
        if st.button("🔍 Analyze Image", type="primary", use_container_width=True):
            with st.spinner("🔄 Processing image with OCR..."):
                files = {
                    "file": (
                        uploaded_img.name,
                        uploaded_img.getvalue(),
                        uploaded_img.type
                    )
                }
                data = call_api("/analyze_image", files=files)
                
                if data:
                    # Show extracted text
                    st.markdown("### 📝 Extracted Text")
                    extracted_text = data.get("translated_text", data.get("input_text", "No text extracted"))
                    st.code(extracted_text, language="text")
                    
                    display_analysis_results(data)

# ========================
# Audio STT Tab
# ========================
elif st.session_state.active_tab == "🎤 Audio STT":
    st.markdown("## 🎤 Audio Speech-to-Text Analysis")
    st.info("Upload an audio file for speech recognition and fraud analysis")
    
    uploaded_audio = st.file_uploader(
        "Choose an audio file...",
        type=["wav", "ogg", "mp3", "m4a", "opus"]
    )
    
    if uploaded_audio:
        st.audio(uploaded_audio, format="audio/wav")
        
        if st.button("🔍 Analyze Audio", type="primary", use_container_width=True):
            with st.spinner("🔄 Processing audio with speech recognition..."):
                files = {
                    "file": (
                        uploaded_audio.name,
                        uploaded_audio.getvalue(),
                        uploaded_audio.type
                    )
                }
                data = call_api("/analyze_audio", files=files)
                
                if data:
                    # Show transcribed text
                    st.markdown("### 📝 Transcribed Text")
                    transcribed_text = data.get("translated_text", data.get("input_text", "No speech detected"))
                    st.code(transcribed_text, language="text")
                    
                    display_analysis_results(data)

# ========================
# Footer
# ========================
st.markdown("---")
st.markdown(f"""
<center>
    <div style="padding: 20px;">
        <p style="font-size: 14px; color: #666;">
            Built with ❤️ using FastAPI • Streamlit • HuggingFace • EasyOCR • SpeechRecognition
        </p>
        <p style="font-size: 12px; color: #999;">
            © {datetime.now().year} Enterprise AI Fraud Detection System
        </p>
        <p style="font-size: 12px; color: #999;">
            🚀 Version 2.0 | Enterprise Ready
        </p>
    </div>
</center>
""", unsafe_allow_html=True)

# Auto-refresh clock
st.markdown("""
<script>
    function updateClock() {
        const now = new Date();
        const timeStr = now.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', second: '2-digit' });
        const dateStr = now.toLocaleDateString('en-US', { year: 'numeric', month: 'long', day: 'numeric' });
        document.querySelector('.live-clock').innerHTML = `🕐 ${timeStr} | 📅 ${dateStr}`;
    }
    setInterval(updateClock, 1000);
</script>
""", unsafe_allow_html=True)