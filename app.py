import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import os
from datetime import datetime

# Import utilities
from utils.engine import (
    calculate_stress_score,
    get_stress_category,
    get_stress_driver_explanation,
    get_detailed_stress_factors,
    generate_recovery_plan,
    adjust_study_scheduler
)
from utils.coach import get_coach_insight
from utils.storage import (
    load_history,
    add_record,
    clear_history,
    get_history_df
)
from utils.pdf_generator import generate_pdf_report

# Page configurations
st.set_page_config(
    page_title="Exam Stress Tester & Study Recovery System",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load CSS Styles
def load_css():
    css_path = os.path.join("assets", "styles.css")
    if os.path.exists(css_path):
        with open(css_path, "r") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css()

# Initialize session state variables
if "student_name" not in st.session_state:
    st.session_state["student_name"] = "Alex"
if "syllabus_completion" not in st.session_state:
    st.session_state["syllabus_completion"] = 70
if "days_left" not in st.session_state:
    st.session_state["days_left"] = 15
if "sleep_quality" not in st.session_state:
    st.session_state["sleep_quality"] = 70
if "mock_trend" not in st.session_state:
    st.session_state["mock_trend"] = "Stable"
if "study_hours" not in st.session_state:
    st.session_state["study_hours"] = 6.0
if "anxiety_level" not in st.session_state:
    st.session_state["anxiety_level"] = 40
if "custom_notes" not in st.session_state:
    st.session_state["custom_notes"] = ""
if "new_subjects" not in st.session_state:
    st.session_state["new_subjects"] = [
        "Financial Reporting (FR)",
        "Advanced Financial Management (AFM)",
        "Advanced Auditing & Professional Ethics",
        "Direct Tax Laws & International Taxation",
        "Indirect Tax Laws (IDT)",
        "Integrated Business Solutions (IBS)"
    ]

# ---------------------------------------------
# SIDEBAR: Coach Profile & API Configuration
# ---------------------------------------------
with st.sidebar:
    st.markdown("### 🎓 Personal Stress Coach Settings")
    st.session_state["student_name"] = st.text_input(
        "Student Name", 
        value=st.session_state["student_name"],
        help="Used to personalize coach feedback and reports."
    )
    
    st.markdown("---")
    st.markdown("#### 🤖 AI Engine Mode")
    api_provider = st.selectbox(
        "AI Provider Model",
        ["Offline Coach (Local Rules)", "Gemini", "OpenAI"],
        help="Select the AI brain. Offline is fast and uses heuristic expert logic. Gemini/OpenAI connect to live API models."
    )
    
    api_key = ""
    if api_provider != "Offline Coach (Local Rules)":
        api_key = st.text_input(
            f"Enter {api_provider} API Key",
            type="password",
            help=f"Your key remains local in your browser session. Used to generate live chat diagnostics."
        )
        if not api_key:
            st.warning(f"No API key entered. App will default to the robust Offline Coach Engine.")
            
    st.markdown("---")
    st.markdown("#### ⚙️ Data Management")
    if st.button("Reset Stress History", help="Clears your local JSON tracking data"):
        clear_history()
        st.success("History cleared!")
        st.rerun()

# ---------------------------------------------
# MAIN APP HEADER
# ---------------------------------------------
st.markdown(
    f"""
    <div class="dashboard-header">
        <h1 style='margin:0; font-size: 2.2rem; font-weight:800;'>🧠 Exam Stress Tester & Study Recovery System</h1>
        <p style='margin:5px 0 0 0; opacity: 0.9; font-size: 1.1rem;'>
            Welcome back, <b>{st.session_state["student_name"]}</b>! Let's optimize your study state, reduce mental load, and build a recovery plan.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

# ---------------------------------------------
# TABS SETUP
# ---------------------------------------------
tab_assess, tab_dash, tab_plan, tab_calm, tab_trends = st.tabs([
    "📝 1. Assess Stress Levels",
    "📊 2. Diagnostics Dashboard",
    "📅 3. Study Recovery Plan",
    "🧘 4. Calm Down Zone",
    "📈 5. History & Trends"
])

# Calculate Stress Diagnostics based on current session inputs
stress_data = calculate_stress_score(
    st.session_state["syllabus_completion"],
    st.session_state["days_left"],
    st.session_state["sleep_quality"],
    st.session_state["anxiety_level"],
    st.session_state["mock_trend"]
)

score = stress_data["final_score"]
components = stress_data["components"]
category_info = get_stress_category(score)
recovery_plan = generate_recovery_plan(score, category_info, components)

# ---------------------------------------------
# TAB 1: ASSESSMENT FORM
# ---------------------------------------------
with tab_assess:
    st.markdown("### 📝 Current Preparation & Wellness Audit")
    st.write("Fill in your exam preparation parameters below. The AI Stress Coach will immediately compute your indicators and update all tabs.")
    
    with st.form("assessment_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("<div class='form-section-header'>📚 Preparation Factors</div>", unsafe_allow_html=True)
            
            st.session_state["syllabus_completion"] = st.slider(
                "Syllabus Completion Percentage (%)",
                min_value=0,
                max_value=100,
                value=st.session_state["syllabus_completion"],
                help="How much of the total test syllabus have you completed and revised?"
            )
            
            st.session_state["days_left"] = st.number_input(
                "Days Remaining for Exam",
                min_value=1,
                max_value=365,
                value=st.session_state["days_left"],
                help="How many days are left until your first exam paper?"
            )
            
            st.session_state["mock_trend"] = st.radio(
                "Recent Mock Test Trend",
                ["Improving", "Stable", "Declining"],
                index=["improving", "stable", "declining"].index(st.session_state["mock_trend"].lower()),
                help="How are your scores trending in practice/mock exams?"
            )
            
            st.session_state["study_hours"] = st.slider(
                "Current Daily Study Hours",
                min_value=0.0,
                max_value=16.0,
                value=st.session_state["study_hours"],
                step=0.5,
                help="How many hours are you currently studying per day?"
            )
            
        with col2:
            st.markdown("<div class='form-section-header'>💆 Wellness & Mental State</div>", unsafe_allow_html=True)
            
            st.session_state["sleep_quality"] = st.slider(
                "Sleep Quality (0-100)",
                min_value=0,
                max_value=100,
                value=st.session_state["sleep_quality"],
                help="Rate your sleep quality over the last few nights (0=insomnia/exhausted, 100=perfectly rested)."
            )
            
            st.session_state["anxiety_level"] = st.slider(
                "Self-Rated Anxiety Level (0-100)",
                min_value=0,
                max_value=100,
                value=st.session_state["anxiety_level"],
                help="How anxious, worried, or tense do you feel right now? (0=fully relaxed, 100=panic)."
            )
            
            st.session_state["custom_notes"] = st.text_area(
                "Additional Notes / Custom Concerns (Optional)",
                value=st.session_state["custom_notes"],
                placeholder="E.g., 'Feeling stuck on organic chemistry', 'Having trouble remembering formulas', 'My parents are expecting high grades.'",
                help="The AI coach will incorporate these notes into your customized analysis."
            )
            
        submit_btn = st.form_submit_button("⚡ Compute & Log Assessment", use_container_width=True)
        
        if submit_btn:
            # Save to JSON storage
            new_record = add_record(
                score,
                st.session_state["syllabus_completion"],
                st.session_state["days_left"],
                st.session_state["sleep_quality"],
                st.session_state["anxiety_level"],
                st.session_state["study_hours"],
                st.session_state["mock_trend"]
            )
            st.success(f"Assessment logged successfully! Stress Score: {score} ({category_info['category']})")
            # Force refresh to update history df and views
            st.rerun()

# ---------------------------------------------
# TAB 2: DIAGNOSTICS DASHBOARD
# ---------------------------------------------
with tab_dash:
    st.markdown("### 📊 Exam Stress & Preparation Diagnostics")
    
    # Grid Layout: Gauge + Key Metric Indicators
    col_gauge, col_metrics = st.columns([1, 1.2])
    
    with col_gauge:
        st.markdown("<div class='glass-card' style='text-align: center;'>", unsafe_allow_html=True)
        st.markdown("<h4>Stress Score Indicator</h4>", unsafe_allow_html=True)
        
        # Plotly Semi-Circular Gauge
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number",
            value=score,
            domain={'x': [0, 1], 'y': [0, 1]},
            number={'font': {'size': 44, 'family': 'Outfit'}, 'suffix': '%'},
            gauge={
                'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "darkblue"},
                'bar': {'color': "#1e3a8a", 'thickness': 0.25},
                'bgcolor': "white",
                'borderwidth': 2,
                'bordercolor': "gray",
                'steps': [
                    {'range': [0, 30], 'color': 'rgba(16, 185, 129, 0.2)'},     # Low (Green)
                    {'range': [30, 60], 'color': 'rgba(59, 130, 246, 0.2)'},    # Balanced (Blue)
                    {'range': [60, 80], 'color': 'rgba(245, 158, 11, 0.2)'},    # High (Orange)
                    {'range': [80, 100], 'color': 'rgba(239, 68, 68, 0.2)'}     # Burnout (Red)
                ],
            }
        ))
        
        fig_gauge.update_layout(
            height=260,
            margin=dict(l=20, r=20, t=30, b=20),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)'
        )
        
        st.plotly_chart(fig_gauge, use_container_width=True)
        
        # Category Badge
        st.markdown(
            f"""
            <div style='text-align: center; margin-top: -10px;'>
                <span class='{category_info["badge_class"]}'>{category_info["category"]} ({category_info["range"]})</span>
            </div>
            """, 
            unsafe_allow_html=True
        )
        st.markdown("</div>", unsafe_allow_html=True)
        
    with col_metrics:
        st.markdown("<div class='glass-card' style='height: 100%;'>", unsafe_allow_html=True)
        st.markdown("<h4>Current Status Parameters</h4>", unsafe_allow_html=True)
        
        # Grid of metrics
        m_col1, m_col2 = st.columns(2)
        with m_col1:
            st.markdown(
                f"""
                <div class='metric-container' style='border-left-color: #10b981; margin-bottom:12px;'>
                    <small style='color:#64748b;'>Syllabus Progress</small>
                    <h3 style='margin:0; font-size:1.6rem;'>{st.session_state["syllabus_completion"]}%</h3>
                </div>
                """, unsafe_allow_html=True
            )
            st.markdown(
                f"""
                <div class='metric-container' style='border-left-color: #f59e0b; margin-bottom:12px;'>
                    <small style='color:#64748b;'>Days Left</small>
                    <h3 style='margin:0; font-size:1.6rem;'>{st.session_state["days_left"]} Days</h3>
                </div>
                """, unsafe_allow_html=True
            )
        with m_col2:
            st.markdown(
                f"""
                <div class='metric-container' style='border-left-color: #3b82f6; margin-bottom:12px;'>
                    <small style='color:#64748b;'>Sleep Quality</small>
                    <h3 style='margin:0; font-size:1.6rem;'>{st.session_state["sleep_quality"]}/100</h3>
                </div>
                """, unsafe_allow_html=True
            )
            st.markdown(
                f"""
                <div class='metric-container' style='border-left-color: #ec4899; margin-bottom:12px;'>
                    <small style='color:#64748b;'>Anxiety Score</small>
                    <h3 style='margin:0; font-size:1.6rem;'>{st.session_state["anxiety_level"]}/100</h3>
                </div>
                """, unsafe_allow_html=True
            )
        st.markdown("</div>", unsafe_allow_html=True)
        
    st.markdown("---")
    
    # -----------------
    # AI COACH INSIGHT
    # -----------------
    st.markdown("### 🤖 Coach Diagnosis & Insights")
    
    # Get insight (caches API if key provided, else rules)
    with st.spinner("AI Coach is analyzing your metrics..."):
        coach_response = get_coach_insight(
            score, 
            category_info, 
            components, 
            api_provider=api_provider if api_provider != "Offline Coach (Local Rules)" else None,
            api_key=api_key,
            custom_notes=st.session_state["custom_notes"]
        )
        
    st.markdown(
        f"""
        <div class="coach-bubble">
            <div class="coach-header">
                <div class="coach-avatar">🎓</div>
                <span>Exam Coach AI</span>
            </div>
            <div style="font-size: 0.97rem; line-height: 1.6; color:#0f5132;">
                {coach_response.replace('\n', '<br>')}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    # -----------------
    # EXPLANATIONS & DRIVERS CHART
    # -----------------
    col_drivers, col_chart = st.columns([1, 1])
    
    with col_drivers:
        st.markdown("#### 🎯 Quick Stress Drivers Summary")
        explanations = get_stress_driver_explanation(components)
        for exp in explanations:
            st.markdown(exp)
            
    with col_chart:
        st.markdown("#### 📊 Impact Weight Distribution")
        # Build bar chart of contributions
        driver_data = []
        for key, info in components.items():
            driver_data.append({
                "Factor": info["label"],
                "Contribution Points": info["contribution"],
                "Max Weight": info["max"]
            })
        df_drivers = pd.DataFrame(driver_data)
        
        fig_drivers = px.bar(
            df_drivers,
            x="Contribution Points",
            y="Factor",
            orientation="h",
            color="Contribution Points",
            color_continuous_scale="Viridis",
            labels={"Contribution Points": "Points added to Stress Score (Max 100)"},
            height=250
        )
        fig_drivers.update_layout(
            margin=dict(l=10, r=10, t=10, b=10),
            coloraxis_showscale=False,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)'
        )
        st.plotly_chart(fig_drivers, use_container_width=True)
        
    st.markdown("---")
    
    # Detailed Stress Factors Grid
    st.markdown("### 🔍 Granular Stress Factors Diagnostic")
    st.write("Review the scientific impact of each factor and recommendations from your coach to downregulate its weight:")
    
    detailed_factors = get_detailed_stress_factors(components)
    
    # Render cards
    for key, f_info in detailed_factors.items():
        st.markdown(
            f"""
            <div class='glass-card' style='border-left: 6px solid {f_info["status_color"]}; margin-bottom: 16px; padding: 20px;'>
                <div style='display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px;'>
                    <h5 style='margin: 0; color: #1e3a8a; font-size: 1.15rem; font-weight:700;'>{f_info["title"]}</h5>
                    <span class='{category_info["badge_class"]}' style='background-color: {f_info["status_color"]}18; color: {f_info["status_color"]}; border: 1px solid {f_info["status_color"]}30; padding: 3px 8px;'>
                        {f_info["badge"]}
                    </span>
                </div>
                <div style='margin-top: 10px; display: flex; gap: 20px; font-size: 0.9rem; color: #475569; font-weight: 500;'>
                    <span>📊 <b>Current State:</b> {f_info["current_value"]}</span>
                    <span>⚡ <b>Stress Points:</b> +{f_info["contribution"]} / {f_info["max"]} max</span>
                </div>
                <div style='margin-top: 10px; font-size: 0.95rem; color: #334155; line-height: 1.5;'>
                    <b>Coach Analysis:</b> {f_info["explanation"]}
                </div>
                <div style='margin-top: 12px; background-color: #f0fdf4; border: 1px solid #bbf7d0; border-radius: 8px; padding: 12px; font-size: 0.9rem; color: #14532d; border-left: 4px solid #22c55e;'>
                    <b>💡 Coach Counter-Action:</b> {f_info["tip"]}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
    st.markdown("---")
    
    # -----------------
    # PDF DOWNLOAD BUTTON
    # -----------------
    st.markdown("#### 📥 Export Report")
    st.write("Generate a formal PDF study recovery brief including all calculated metrics, study schedule, and AI Coach responses.")
    
    # Try generating schedule for report integration
    current_schedule = adjust_study_scheduler(
        st.session_state["new_subjects"],
        st.session_state["days_left"],
        score
    )
    
    pdf_bytes = generate_pdf_report(
        score,
        category_info,
        components,
        coach_response,
        recovery_plan,
        current_schedule
    )
    
    st.download_button(
        label="Download PDF Diagnostic Report 📄",
        data=pdf_bytes,
        file_name=f"Exam_Stress_Recovery_Report_{st.session_state['student_name']}.pdf",
        mime="application/pdf",
        use_container_width=True
    )

# ---------------------------------------------
# TAB 3: STUDY RECOVERY PLAN & ADJUSTMENT SCHEDULER
# ---------------------------------------------
with tab_plan:
    st.markdown("### 📅 Adaptive Study & Recovery Plan")
    st.write("Stress changes how your brain processes details. Here are recommendations tailored to your stress state.")
    
    col_hours, col_tech = st.columns([1, 2])
    
    with col_hours:
        st.markdown(
            f"""
            <div class='glass-card' style='text-align: center; border-left: 5px solid #3b82f6;'>
                <small style='color: #64748b;'>Recommended Cap</small>
                <h2 style='margin: 5px 0; color: #1e3a8a;'>{recovery_plan["recommended_hours"]} Hrs / Day</h2>
                <p style='font-size: 0.85rem; color:#475569;'>Limit study to avoid memory breakdown</p>
            </div>
            """, unsafe_allow_html=True
        )
        st.markdown(
            f"""
            <div class='glass-card' style='text-align: center; border-left: 5px solid #10b981;'>
                <small style='color: #64748b;'>Rest Interval</small>
                <h3 style='margin: 5px 0; color: #065f46; font-size: 1.2rem;'>{recovery_plan["break_recommendation"]}</h3>
            </div>
            """, unsafe_allow_html=True
        )
        
    with col_tech:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.markdown("<h4>🧠 Recommended Study Methodologies</h4>", unsafe_allow_html=True)
        for tech in recovery_plan["active_techniques"]:
            st.markdown(tech)
        st.markdown("</div>", unsafe_allow_html=True)
        
    st.markdown("### ⚙️ Auto-Adjusted Study Scheduler")
    st.write("Enter your exam subjects below. The scheduler will distribute them across the remaining days, inserting necessary rest blocks based on your stress level.")
    
    # Subject Entry Inputs
    subject_input = st.text_input("Enter Subjects (Comma Separated)", value=", ".join(st.session_state["new_subjects"]))
    subjects_list = [s.strip() for s in subject_input.split(",") if s.strip()]
    if subjects_list:
        st.session_state["new_subjects"] = subjects_list
        
    # Generate schedule
    schedule_data = adjust_study_scheduler(
        st.session_state["new_subjects"],
        st.session_state["days_left"],
        score
    )
    
    # Render Schedule Results
    st.markdown(
        f"""
        <div style='background-color: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 15px; margin-bottom: 20px;'>
            💡 <b>Scheduler Analysis:</b> Allocated <b>{schedule_data['study_days']} study days</b> and <b>{schedule_data['rest_days']} restorative buffer days</b>. 
            Your daily intensity cap is scaled to <b>{schedule_data['intensity_percentage']}%</b> of max potential to safeguard your cognitive bandwidth.
        </div>
        """,
        unsafe_allow_html=True
    )
    
    # Display schedule dataframe
    df_sched = pd.DataFrame(schedule_data["schedule"])
    if not df_sched.empty:
        df_sched.columns = ["Subject/Task", "Allocated Days", "Study Target (Hrs/Day)", "Revision Focus Mode", "Buffer Days (per week)"]
        st.dataframe(df_sched, use_container_width=True, hide_index=True)
        
    st.markdown("<div class='form-section-header'>🛑 Critical Stress Warnings</div>", unsafe_allow_html=True)
    for warning in recovery_plan["what_not_to_do"]:
        st.markdown(
            f"""
            <div class='advice-card danger'>
                <div class='advice-title'>⚠️ Avoid This</div>
                <div class='advice-body'>{warning}</div>
            </div>
            """, unsafe_allow_html=True
        )

# ---------------------------------------------
# TAB 4: CALM DOWN ZONE (BREATHING TIMER)
# ---------------------------------------------
with tab_calm:
    st.markdown("### 🧘 Calm Down & Breathing Assistant")
    st.write("Reduce your heart rate and lower cortisol immediately. Follow the animated bubble below. It expands on inhale and contracts on exhale.")
    
    # Calm Down layout
    col_bubble, col_info = st.columns([1.2, 1])
    
    with col_bubble:
        st.markdown("<div class='glass-card' style='text-align: center; display:flex; flex-direction:column; align-items:center;'>", unsafe_allow_html=True)
        
        # Embed Breathing Circle Animation & JS phase updater
        breathing_html = """
        <div class="breath-wrapper">
            <div class="breath-halo"></div>
            <div id="breath-bubble" class="breath-circle">INHALING...</div>
        </div>
        
        <div id="instruction-board" style="font-family:'Outfit'; text-align:center; font-size:1.1rem; font-weight:600; color:#1e3a8a; margin-top:-20px; min-height: 40px;">
            Inhale deeply through your nose. (4s)
        </div>
        
        <script>
            const bubble = document.getElementById('breath-bubble');
            const board = document.getElementById('instruction-board');
            
            const phases = [
                { text: "INHALING...", instr: "Inhale slowly and deeply through your nose. (4s)" },
                { text: "HOLDING...", instr: "Hold the air in your lungs. Calm your shoulders. (4s)" },
                { text: "EXHALING...", instr: "Exhale slowly through your mouth, releasing tension. (4s)" },
                { text: "HOLDING...", instr: "Hold your lungs empty before the next breath. (4s)" }
            ];
            
            let phaseIndex = 0;
            
            function updateBreathing() {
                phaseIndex = (phaseIndex + 1) % 4;
                const current = phases[phaseIndex];
                bubble.innerText = current.text;
                board.innerText = current.instr;
            }
            
            // Sync interval to 4 seconds (4000ms) matching keyframes
            setInterval(updateBreathing, 4000);
        </script>
        
        <style>
            /* Embed fonts and class definitions for sandboxed iframe compatibility */
            @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap');
            
            .breath-wrapper {
                display: flex;
                flex-direction: column;
                align-items: center;
                justify-content: center;
                height: 280px;
                width: 100%;
                margin: 10px 0;
                position: relative;
            }

            .breath-circle {
                width: 120px;
                height: 120px;
                border-radius: 50%;
                background: radial-gradient(circle, rgba(59, 130, 246, 0.6) 0%, rgba(30, 58, 138, 0.9) 100%);
                box-shadow: 0 0 40px rgba(59, 130, 246, 0.6), inset 0 0 20px rgba(255, 255, 255, 0.3);
                display: flex;
                align-items: center;
                justify-content: center;
                color: white;
                font-family: 'Outfit', sans-serif;
                font-weight: 700;
                font-size: 0.9rem;
                letter-spacing: 1px;
                animation: breathing 16s infinite ease-in-out;
                user-select: none;
                z-index: 2;
            }

            .breath-halo {
                position: absolute;
                width: 120px;
                height: 120px;
                border-radius: 50%;
                border: 2px solid rgba(59, 130, 246, 0.3);
                animation: breathing-halo 16s infinite ease-in-out;
                z-index: 1;
            }

            @keyframes breathing {
                0% { transform: scale(1.0); background: radial-gradient(circle, rgba(59, 130, 246, 0.6) 0%, rgba(30, 58, 138, 0.9) 100%); box-shadow: 0 0 30px rgba(59, 130, 246, 0.4); }
                25% { transform: scale(1.6); background: radial-gradient(circle, rgba(147, 197, 253, 0.8) 0%, rgba(59, 130, 246, 1) 100%); box-shadow: 0 0 60px rgba(147, 197, 253, 0.8); }
                50% { transform: scale(1.6); background: radial-gradient(circle, rgba(147, 197, 253, 0.8) 0%, rgba(59, 130, 246, 1) 100%); box-shadow: 0 0 60px rgba(147, 197, 253, 0.8); }
                75% { transform: scale(1.0); background: radial-gradient(circle, rgba(59, 130, 246, 0.6) 0%, rgba(30, 58, 138, 0.9) 100%); box-shadow: 0 0 30px rgba(59, 130, 246, 0.4); }
                100% { transform: scale(1.0); background: radial-gradient(circle, rgba(59, 130, 246, 0.6) 0%, rgba(30, 58, 138, 0.9) 100%); box-shadow: 0 0 30px rgba(59, 130, 246, 0.4); }
            }

            @keyframes breathing-halo {
                0% { transform: scale(1.0); opacity: 0.8; }
                25% { transform: scale(2.2); opacity: 0.2; }
                50% { transform: scale(2.2); opacity: 0.2; }
                75% { transform: scale(1.0); opacity: 0.8; }
                100% { transform: scale(1.0); opacity: 0.8; }
            }
        </style>
        """
        
        st.components.v1.html(breathing_html, height=350)
        st.markdown("</div>", unsafe_allow_html=True)
        
    with col_info:
        st.markdown("#### 💡 Guided Box Breathing Tutorial")
        st.write(
            """
            Box breathing (also known as four-square breathing) is used by athletes, Navy SEALs, and students alike 
            to clear the mind and reboot the autonomic nervous system.
            
            **Cycle breakdown:**
            1. **Inhale (4s)**: Breathe in, expanding your stomach and chest.
            2. **Hold (4s)**: Suspend breath calmly without straining.
            3. **Exhale (4s)**: Let all the air pass out naturally.
            4. **Hold (4s)**: Relax with empty lungs before repeating.
            """
        )
        st.markdown("---")
        st.markdown("#### 🎧 Suggested Flow Sounds (Ambient)")
        st.markdown("- [Study Lofi Ambient Radio](https://www.youtube.com/watch?v=jfKfPfyJRdk) (Focus & Calm)")
        st.markdown("- [Deep Alpha Waves (Binaural Beats)](https://www.youtube.com/watch?v=WPni755-Krg) (Flow & Retention)")
        st.markdown("- [Heavy Rain Sounds](https://www.youtube.com/watch?v=q76bN0Gy6zo) (Soothing & Relaxation)")

# ---------------------------------------------
# TAB 5: HISTORY & TRENDS
# ---------------------------------------------
with tab_trends:
    st.markdown("### 📈 Historical Stress Tracking Trends")
    st.write("Review how your preparation progress directly correlates with stress levels over successive logs.")
    
    # Load DataFrame
    df_history = get_history_df()
    
    if df_history.empty or len(df_history) < 2:
        st.info("Log at least two stress assessments in the 'Assess Stress Levels' tab to generate tracking history visualizations.")
        if df_history.empty:
            st.stop()
            
    # Chart 1: Stress Score Trend
    st.markdown("#### 📉 Stress Level Trend Over Time")
    fig_line_stress = px.line(
        df_history,
        x="timestamp",
        y="stress_score",
        markers=True,
        line_shape="spline",
        labels={"timestamp": "Logged Time", "stress_score": "Stress Score (0-100)"},
        color_discrete_sequence=["#1e3a8a"]
    )
    fig_line_stress.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        yaxis_range=[0, 105]
    )
    st.plotly_chart(fig_line_stress, use_container_width=True)
    
    # Chart 2: Correlation metrics (Syllabus Progress vs. Stress Level)
    st.markdown("#### 📚 Syllabus Completion vs. Stress Level")
    fig_scatter = px.line(
        df_history,
        x="timestamp",
        y=["stress_score", "syllabus_completion"],
        markers=True,
        labels={"value": "Percentage (%)", "timestamp": "Logged Time", "variable": "Indicator"},
        color_discrete_map={"stress_score": "#ef4444", "syllabus_completion": "#10b981"}
    )
    fig_scatter.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )
    st.plotly_chart(fig_scatter, use_container_width=True)
    
    # Chart 3: Correlation (Sleep vs Stress)
    st.markdown("#### 💤 Sleep Quality vs. Stress Level Correlation")
    fig_sleep = px.scatter(
        df_history,
        x="sleep_quality",
        y="stress_score",
        size="study_hours",
        color="anxiety_level",
        color_continuous_scale="Reds",
        labels={
            "sleep_quality": "Sleep Quality (0-100)", 
            "stress_score": "Stress Score",
            "study_hours": "Study Hours",
            "anxiety_level": "Anxiety Level"
        },
        title="Bubble size = Study Hours | Color = Anxiety Level"
    )
    fig_sleep.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )
    st.plotly_chart(fig_sleep, use_container_width=True)
