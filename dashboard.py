import streamlit as st
from streamlit_autorefresh import st_autorefresh
import pandas as pd
import db_manager
import altair as alt

# Set page config
st.set_page_config(
    page_title="Exam Integrity Dashboard",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom Styling (Dark Glassmorphism Theme)
st.markdown("""
    <style>
    /* Global Background and Fonts */
    .stApp {
        background: linear-gradient(135deg, #0e1117 0%, #161a24 100%);
        color: #e0e6ed;
    }
    
    /* Title Styling */
    .dashboard-title {
        font-family: 'Outfit', 'Inter', sans-serif;
        font-weight: 800;
        font-size: 2.8rem;
        background: linear-gradient(90deg, #ff4b4b 0%, #ff7676 50%, #ff8a00 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
        text-align: center;
        text-transform: uppercase;
        letter-spacing: 2px;
    }
    
    .dashboard-subtitle {
        font-family: 'Inter', sans-serif;
        font-size: 1.1rem;
        color: #8892b0;
        text-align: center;
        margin-bottom: 2rem;
    }

    /* Cards Styling */
    .metric-card {
        background: rgba(30, 37, 53, 0.45);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 1.5rem;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        transition: transform 0.3s ease, border-color 0.3s ease;
    }
    .metric-card:hover {
        transform: translateY(-5px);
        border-color: rgba(255, 75, 75, 0.4);
    }
    .metric-title {
        font-size: 0.9rem;
        font-weight: 600;
        color: #8892b0;
        text-transform: uppercase;
        margin-bottom: 0.5rem;
    }
    .metric-value {
        font-size: 2.2rem;
        font-weight: 800;
        color: #ffffff;
        margin-bottom: 0.2rem;
    }
    
    /* Risk Badges */
    .badge {
        padding: 4px 10px;
        border-radius: 8px;
        font-weight: bold;
        font-size: 0.85rem;
        text-align: center;
        display: inline-block;
    }
    .badge-high {
        background-color: rgba(255, 75, 75, 0.15);
        color: #ff4b4b;
        border: 1px solid rgba(255, 75, 75, 0.4);
    }
    .badge-medium {
        background-color: rgba(255, 138, 0, 0.15);
        color: #ff8a00;
        border: 1px solid rgba(255, 138, 0, 0.4);
    }
    .badge-low {
        background-color: rgba(9, 185, 115, 0.15);
        color: #09b973;
        border: 1px solid rgba(9, 185, 115, 0.4);
    }
    /* Table Styling */
    table {
        width: 100%;
        border-collapse: collapse;
        margin: 1rem 0;
        font-family: 'Inter', sans-serif;
        background: rgba(30, 37, 53, 0.3);
        border-radius: 12px;
        overflow: hidden;
        border: 1px solid rgba(255, 255, 255, 0.05);
    }
    th {
        background-color: rgba(255, 255, 255, 0.05);
        color: #ffffff;
        text-align: left;
        padding: 12px 16px;
        font-weight: 600;
        font-size: 0.95rem;
        border-bottom: 1px solid rgba(255, 255, 255, 0.1);
    }
    td {
        padding: 12px 16px;
        color: #e0e6ed;
        font-size: 0.9rem;
        border-bottom: 1px solid rgba(255, 255, 255, 0.05);
    }
    tr:last-child td {
        border-bottom: none;
    }
    tr:hover td {
        background-color: rgba(255, 255, 255, 0.03);
    }
    </style>
""",unsafe_allow_html=True)

# Auto-refresh every 2 seconds
st_autorefresh(interval=2000, key="datarefresh")

# Header
st.markdown("<h1 class='dashboard-title'>🛡️ AI Exam Monitoring Center</h1>", unsafe_allow_html=True)
st.markdown("<p class='dashboard-subtitle'>Real-time Student Behavior Analysis & Cheating Detection</p>", unsafe_allow_html=True)

# Fetch Data
events = db_manager.get_all_events()
summary = db_manager.get_student_summary()

# Metrics Calculations
total_incidents = len(events)
total_students = len(summary)
high_risk_students = sum(1 for s in summary if s["risk_level"] == "HIGH")
med_risk_students = sum(1 for s in summary if s["risk_level"] == "MEDIUM")

# Metric Layout
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">👥 Monitored Students</div>
            <div class="metric-value">{total_students}</div>
            <div style="color: #8892b0; font-size: 0.8rem;">Currently Tracked</div>
        </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">⚠️ Total Incidents</div>
            <div class="metric-value" style="color: #ff4b4b;">{total_incidents}</div>
            <div style="color: #8892b0; font-size: 0.8rem;">Logged in SQLite</div>
        </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">🛑 High Risk Students</div>
            <div class="metric-value" style="color: #ff4b4b;">{high_risk_students}</div>
            <div style="color: #8892b0; font-size: 0.8rem;">Requires Attention</div>
        </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">⚡ Medium Risk Students</div>
            <div class="metric-value" style="color: #ff8a00;">{med_risk_students}</div>
            <div style="color: #8892b0; font-size: 0.8rem;">Under Surveillance</div>
        </div>
    """, unsafe_allow_html=True)

st.write("")
st.write("")

# Alerts if High Risk detected
if high_risk_students > 0:
    st.error(f"⚠️ **ATTENTION REQUIRED:** {high_risk_students} student(s) have reached **HIGH RISK** levels. Review the suspicious behavior logs immediately.")

# Content Columns
chart_col, data_col = st.columns([1, 1])

with chart_col:
    st.markdown("### 📊 Analytics Insights")
    
    if total_incidents > 0:
        # DF for charts
        df_events = pd.DataFrame(events)
        df_summary = pd.DataFrame(summary)
        
        # Incident Count Bar Chart
        st.markdown("#### Incidents per Student ID")
        bar_chart = alt.Chart(df_summary).mark_bar(
            cornerRadiusTopLeft=5,
            cornerRadiusTopRight=5,
            color="#ff4b4b"
        ).encode(
            x=alt.X("student_id:N", title="Student ID", sort="-y"),
            y=alt.Y("incident_count:Q", title="Incident Count"),
            tooltip=["student_id", "incident_count", "max_score"]
        ).properties(height=200, width=500)
        
        st.altair_chart(bar_chart, use_container_width=True)
        
        # Risk level distribution donut chart
        st.markdown("#### Risk Level Distribution")
        risk_counts = df_summary["risk_level"].value_counts().reset_index()
        risk_counts.columns = ["Risk Level", "Count"]
        
        pie_chart = alt.Chart(risk_counts).mark_arc(innerRadius=45).encode(
            theta=alt.Theta(field="Count", type="quantitative"),
            color=alt.Color(field="Risk Level", type="nominal", scale=alt.Scale(
                domain=["HIGH", "MEDIUM", "LOW"],
                range=["#ff4b4b", "#ff8a00", "#09b973"]
            )),
            tooltip=["Risk Level", "Count"]
        ).properties(height=200, width=500)
        
        st.altair_chart(pie_chart, use_container_width=True)
    else:
        st.info("No data logged yet. Waiting for AI system detection events...")

with data_col:
    st.markdown("### 📋 Student Summary List")
    if total_students > 0:
        # Design a pretty table using pandas/streamlit markdown
        summary_data = []
        for s in summary:
            # Color risk level manually
            badge_class = "badge-low"
            if s["risk_level"] == "HIGH":
                badge_class = "badge-high"
            elif s["risk_level"] == "MEDIUM":
                badge_class = "badge-medium"
            
            summary_data.append({
                "Student ID": f"**Student {s['student_id']}**",
                "Incidents": s["incident_count"],
                "Highest Score": f"{s['max_score']:.2f}",
                "Risk Level": f'<span class="badge {badge_class}">{s["risk_level"]}</span>'
            })
            
        df_show = pd.DataFrame(summary_data)
        st.markdown(df_show.to_html(escape=False, index=False), unsafe_allow_html=True)
    else:
        st.info("No student summary available. All students are currently clean.")

st.markdown("---")

# Full Live Events Log
st.markdown("### 🔔 Live Suspicious Events Log")
if total_incidents > 0:
    df_all = pd.DataFrame(events)
    # Re-order and rename columns
    df_all_show = df_all[["id", "student_id", "timestamp", "score", "event_type"]].copy()
    df_all_show.columns = ["Event ID", "Student ID", "Timestamp", "Total Score", "Detection Type"]
    
    # Format Score
    df_all_show["Total Score"] = df_all_show["Total Score"].map(lambda x: f"{x:.2f}")
    
    # Filter
    student_ids = ["All"] + list(df_all_show["Student ID"].unique())
    selected_student = st.selectbox("Filter events by Student ID:", student_ids)
    
    if selected_student != "All":
        df_all_show = df_all_show[df_all_show["Student ID"] == selected_student]
        
    st.dataframe(df_all_show, use_container_width=True, hide_index=True)
else:
    st.info("Live log is empty. Suspicious behaviors will be displayed here in real-time.")

# Utility Sidebar for controls
with st.sidebar:
    st.markdown("### 🛡️ System Controls")
    st.write("Settings & Database options")
    
    if st.button("🗑️ Clear Logs / Reset DB", use_container_width=True):
        db_manager.clear_db()
        st.success("Database logs cleared successfully!")
        if hasattr(st, "rerun"):
            st.rerun()
        else:
            st.experimental_rerun()
