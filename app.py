import streamlit as st
import pandas as pd
import sqlite3
import time
from datetime import datetime
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
import plotly.express as px

from database import (
    create_database, add_complaint, get_complaints,
    update_complaint_status, add_complaint_feedback,
    verify_student, verify_admin, register_student
)
from utils import find_similar_complaints

# ============= PAGE CONFIG =============
st.set_page_config(
    page_title="Smart Campus AI",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============= ML MODEL INITIALIZATION =============
@st.cache_resource
def load_ml_model():
    texts = [
        "wifi is not working","internet connection is slow","network is unavailable",
        "projector is not working","classroom fan is broken","classroom lights are not working",
        "lab computer is not working","laboratory system has stopped",
        "electricity is unavailable","power failure in building",
        "bus is late","college bus did not arrive",
        "library book is missing","library timing problem",
        "hostel water problem","hostel room issue"
    ]
    labels = [
        "Network","Network","Network","Classroom","Classroom","Classroom",
        "Laboratory","Laboratory","Electricity","Electricity",
        "Transport","Transport","Library","Library","Hostel","Hostel"
    ]
    vec = TfidfVectorizer()
    model = LogisticRegression().fit(vec.fit_transform(texts), labels)
    return model, vec

model, vectorizer = load_ml_model()

def classify_complaint(text):
    return model.predict(vectorizer.transform([text]))[0]

def determine_priority(text):
    text = text.lower()
    high_keywords = ["emergency","danger","fire","accident","security","electric shock","critical","urgent"]
    medium_keywords = ["broken","slow","problem","issue","not working"]
    
    for w in high_keywords:
        if w in text: return "High", f"Critical keyword: {w}"
    for w in medium_keywords:
        if w in text: return "Medium", f"Priority keyword: {w}"
    return "Low", "Standard report"

def get_department(category):
    departments = {
        "Network":"IT Department", "Classroom":"Administration",
        "Laboratory":"Lab Department", "Electricity":"Electrical Department",
        "Transport":"Transport Department", "Library":"Library Department",
        "Hostel":"Hostel Department"
    }
    return departments.get(category, "Administration")

# ============= ULTRA 3D ANIMATED & GLASSMORPHIC STYLING (FIXED) =============
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap');

    html, body, p, h1, h2, h3, h4, label, span {
        font-family: 'Poppins', sans-serif;
    }

    /* 3D Animated Background */
    html, body, [data-testid="stAppViewContainer"] {
        background: radial-gradient(circle at 50% 10%, #1e1b4b 0%, #0f172a 50%, #020617 100%) !important;
        background-attachment: fixed !important;
        color: #f1f5f9 !important;
    }

    [data-testid="stMainBlockContainer"] {
        background: transparent !important;
        padding-top: 2rem !important;
    }

    /* 3D Floating Keyframe Animation */
    @keyframes float3D {
        0%, 100% {
            transform: translateY(0px);
            box-shadow: 0 20px 50px rgba(0, 242, 254, 0.15), 0 10px 20px rgba(0, 0, 0, 0.6);
        }
        50% {
            transform: translateY(-6px);
            box-shadow: 0 30px 60px rgba(0, 242, 254, 0.3), 0 15px 30px rgba(0, 0, 0, 0.7);
        }
    }

    /* 3D Floating Glass Card */
    div[data-testid="stForm"] {
        background: rgba(15, 23, 42, 0.8) !important;
        border: 1px solid rgba(0, 242, 254, 0.3) !important;
        border-radius: 24px !important;
        padding: 2.2rem !important;
        backdrop-filter: blur(20px) !important;
        animation: float3D 6s ease-in-out infinite !important;
    }

    /* Input Container Fix (Resolves Eye Icon Overlap) */
    [data-testid="stTextInputRootElement"] > div {
        background: rgba(2, 6, 23, 0.8) !important;
        border: 1.5px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 14px !important;
        transition: all 0.3s ease !important;
    }

    [data-testid="stTextInputRootElement"] > div:focus-within {
        border-color: #00f2fe !important;
        box-shadow: 0 0 18px rgba(0, 242, 254, 0.35) !important;
    }

    .stTextInput input {
        background: transparent !important;
        border: none !important;
        color: #ffffff !important;
        padding: 0.85rem 1rem !important;
        font-size: 0.95rem !important;
        box-shadow: none !important;
    }

    /* Fix Streamlit Password Toggle Button */
    [data-testid="stTextInputRootElement"] button {
        background: transparent !important;
        border: none !important;
        color: #94a3b8 !important;
        box-shadow: none !important;
        padding-right: 0.75rem !important;
    }

    /* 3D Pressable Button with Solid Push Shadow */
    .stButton > button {
        width: 100% !important;
        min-height: 48px !important;
        border-radius: 14px !important;
        font-weight: 700 !important;
        font-size: 0.95rem !important;
        letter-spacing: 0.5px !important;
        border: none !important;
        background: linear-gradient(135deg, #00f2fe 0%, #4facfe 50%, #7000ff 100%) !important;
        color: #ffffff !important;
        cursor: pointer !important;
        box-shadow: 0 6px 0 #2b0066, 0 12px 20px rgba(0, 242, 254, 0.3) !important;
        transition: all 0.12s ease !important;
    }

    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 0 #2b0066, 0 16px 25px rgba(0, 242, 254, 0.45) !important;
    }

    .stButton > button:active {
        transform: translateY(5px) !important;
        box-shadow: 0 1px 0 #2b0066, 0 4px 8px rgba(0, 242, 254, 0.2) !important;
    }

    /* Tabs Styling */
    .stTabs [role="tablist"] {
        gap: 12px;
        border-bottom: 2px solid rgba(255, 255, 255, 0.08);
        padding-bottom: 8px;
    }

    .stTabs [role="tab"] {
        background: rgba(255, 255, 255, 0.03) !important;
        border-radius: 12px !important;
        padding: 0.6rem 1.4rem !important;
        color: #94a3b8 !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
    }

    .stTabs [role="tab"][aria-selected="true"] {
        background: linear-gradient(135deg, rgba(0, 242, 254, 0.2), rgba(112, 0, 255, 0.2)) !important;
        color: #00f2fe !important;
        border: 1px solid rgba(0, 242, 254, 0.4) !important;
        box-shadow: 0 4px 15px rgba(0, 242, 254, 0.2) !important;
    }
</style>
""", unsafe_allow_html=True)

# ============= SESSION STATE =============
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "user_role" not in st.session_state:
    st.session_state.user_role = None
if "username" not in st.session_state:
    st.session_state.username = None
if "show_analysis" not in st.session_state:
    st.session_state.show_analysis = False
if "analysis_data" not in st.session_state:
    st.session_state.analysis_data = None

def logout():
    st.session_state.logged_in = False
    st.session_state.user_role = None
    st.session_state.username = None
    st.session_state.show_analysis = False
    st.session_state.analysis_data = None
    st.rerun()

# ============= 3D LOGIN / AUTHENTICATION PAGE =============
def render_auth_view():
    st.markdown("""
    <div style='text-align: center; margin: 1.5rem 0 2rem 0;'>
        <h1 style='font-size: 3rem; font-weight: 800; background: linear-gradient(135deg, #00f2fe 0%, #4facfe 50%, #7000ff 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin-bottom: 0.5rem;'>
            🎓 Smart Campus Portal
        </h1>
        <p style='color: #94a3b8; font-size: 1.05rem;'>Autonomous AI-Driven Issue Resolution System</p>
    </div>
    """, unsafe_allow_html=True)

    _, col2, _ = st.columns([1, 1.6, 1])
    with col2:
        tab_student_login, tab_student_signup, tab_admin_login = st.tabs([
            "👨‍🎓 Student Login", "✨ Register New", "🛡️ Admin Access"
        ])

        with tab_student_login:
            with st.form("student_login_form"):
                st.markdown("#### 🔐 Student Portal Sign In")
                student_user = st.text_input("Username / Student ID", placeholder="e.g. Akmal")
                student_pass = st.text_input("Password", type="password", placeholder="••••••••")
                submit_student = st.form_submit_button("Sign In to Portal")

                if submit_student:
                    if not student_user.strip() or not student_pass.strip():
                        st.warning("⚠️ Please enter both username and password.")
                    elif verify_student(student_user, student_pass):
                        st.session_state.logged_in = True
                        st.session_state.user_role = "Student"
                        st.session_state.username = student_user.strip()
                        st.success("✅ Welcome back! Loading portal...")
                        time.sleep(0.5)
                        st.rerun()
                    else:
                        st.error("❌ Invalid credentials. Create an account via 'Register New' tab.")

        with tab_student_signup:
            with st.form("student_signup_form"):
                st.markdown("#### ✨ Create Student Account")
                new_user = st.text_input("Choose Username / ID", placeholder="e.g. Akmal")
                new_pass = st.text_input("Create Password", type="password", placeholder="••••••••")
                confirm_pass = st.text_input("Confirm Password", type="password", placeholder="••••••••")
                submit_signup = st.form_submit_button("Register Account")

                if submit_signup:
                    if not new_user.strip() or not new_pass.strip():
                        st.warning("⚠️ All fields are mandatory.")
                    elif new_pass != confirm_pass:
                        st.error("❌ Passwords do not match.")
                    else:
                        success, msg = register_student(new_user, new_pass)
                        if success:
                            st.success(f"✅ {msg}")
                        else:
                            st.error(f"❌ {msg}")

        with tab_admin_login:
            with st.form("admin_login_form"):
                st.markdown("#### 🛡️ Administrator Login")
                admin_user = st.text_input("Admin ID", placeholder="admin")
                admin_pass = st.text_input("Password", type="password", placeholder="••••••••")
                submit_admin = st.form_submit_button("Authenticate Admin")

                if submit_admin:
                    if not admin_user.strip() or not admin_pass.strip():
                        st.warning("⚠️ Credentials required.")
                    elif verify_admin(admin_user, admin_pass):
                        st.session_state.logged_in = True
                        st.session_state.user_role = "Admin"
                        st.session_state.username = admin_user.strip()
                        st.success("✅ Admin Access Authorized!")
                        time.sleep(0.5)
                        st.rerun()
                    else:
                        st.error("❌ Access denied. Invalid administrator credentials.")

# ============= MAIN LOGGED-IN PORTAL =============
if not st.session_state.logged_in:
    render_auth_view()
else:
    # Sidebar Info
    st.sidebar.markdown(f"""
    <div style='text-align: center; padding: 1rem 0; border-bottom: 1px solid rgba(0, 242, 254, 0.2); margin-bottom: 1rem;'>
        <h2 style='font-size: 1.5rem; margin: 0; color: #00f2fe;'>🚀 Smart Campus</h2>
        <span style='background: rgba(0, 242, 254, 0.15); color: #00f2fe; padding: 3px 12px; border-radius: 12px; font-size: 0.75rem; font-weight: 700; border: 1px solid rgba(0, 242, 254, 0.3);'>
            {st.session_state.user_role.upper()} PORTAL
        </span>
        <p style='color: #cbd5e1; font-size: 0.9rem; margin-top: 0.5rem;'>User: <b>{st.session_state.username}</b></p>
    </div>
    """, unsafe_allow_html=True)

    if st.sidebar.button("🚪 Sign Out", use_container_width=True):
        logout()

    st.sidebar.markdown("---")

    if st.session_state.user_role == "Admin":
        nav_options = ["📊 Admin Dashboard", "📈 Analytics", "📝 Submit Complaint", "📱 Track Complaints"]
    else:
        nav_options = ["📝 Submit Complaint", "📱 Track Complaints"]

    page = st.sidebar.radio("Navigation", nav_options)

    # 1. SUBMIT COMPLAINT
    if page == "📝 Submit Complaint":
        st.markdown("<h1 style='color: #00f2fe;'>📝 Submit New Complaint</h1>", unsafe_allow_html=True)
        col1, col2 = st.columns([2, 1])

        with col1:
            name = st.text_input("Full Name", value=st.session_state.username)
            email = st.text_input("Email Address", placeholder="name@college.edu")
            complaint = st.text_area("Complaint Details", placeholder="Explain the issue clearly...", height=140)

        with col2:
            st.markdown("### ⚡ AI Automated Prioritization")
            st.info("Our NLP model categorizes the complaint and assigns urgency levels instantly.")

        if st.button("🤖 Analyze Complaint with AI", use_container_width=True):
            if not name.strip() or not email.strip() or not complaint.strip():
                st.error("Please fill in all fields.")
            else:
                with st.spinner("Analyzing complaint..."):
                    cat = classify_complaint(complaint)
                    prio, prio_reason = determine_priority(complaint)
                    dept = get_department(cat)
                    sim = find_similar_complaints(complaint)

                    st.session_state.show_analysis = True
                    st.session_state.analysis_data = {
                        "name": name, "email": email, "complaint": complaint,
                        "category": cat, "priority": prio, "priority_reason": prio_reason,
                        "department": dept, "similar": sim
                    }

        if st.session_state.show_analysis and st.session_state.analysis_data:
            data = st.session_state.analysis_data
            st.markdown("---")
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Category", data["category"])
            c2.metric("Priority", data["priority"])
            c3.metric("Department", data["department"])
            c4.metric("Similar Issues", len(data["similar"]))

            if st.button("✅ Confirm & Submit Ticket", use_container_width=True):
                add_complaint(data["name"], data["email"], data["complaint"], data["category"], data["priority"], data["department"], "Submitted")
                st.balloons()
                st.success("🎉 Complaint registered successfully!")
                st.session_state.show_analysis = False
                st.session_state.analysis_data = None
                time.sleep(1.5)
                st.rerun()

    # 2. TRACK COMPLAINTS
    elif page == "📱 Track Complaints":
        st.markdown("<h1 style='color: #00f2fe;'>📱 Complaint Registry</h1>", unsafe_allow_html=True)
        records = get_complaints()

        if not records:
            st.info("No records found in database.")
        else:
            df = pd.DataFrame(records, columns=[
                "ID", "Name", "Email", "Complaint", "Category", "Priority",
                "Department", "Status", "Created", "Assigned", "Resolved",
                "Resolution", "Rating", "Feedback"
            ])
            for _, row in df.iterrows():
                with st.container():
                    c1, c2, c3 = st.columns([2, 1, 1])
                    c1.markdown(f"**Ticket #{row['ID']} - {row['Category']}** ({row['Name']})")
                    c1.caption(row['Complaint'])
                    c2.metric("Status", row['Status'])
                    c3.metric("Priority", row['Priority'])

                    if row['Status'] == 'Resolved' and pd.isna(row['Rating']):
                        rating = st.slider("Feedback Rating", 1, 5, 5, key=f"r_{row['ID']}")
                        feedback = st.text_input("Resolution Comments", key=f"f_{row['ID']}")
                        if st.button("Submit Feedback", key=f"btn_{row['ID']}"):
                            add_complaint_feedback(row['ID'], rating, feedback)
                            st.success("Feedback submitted!")
                            st.rerun()

    # 3. ADMIN DASHBOARD
    elif page == "📊 Admin Dashboard":
        st.markdown("<h1 style='color: #00f2fe;'>📊 Administrator Operations</h1>", unsafe_allow_html=True)
        records = get_complaints()

        if not records:
            st.info("No complaints found.")
        else:
            df = pd.DataFrame(records, columns=[
                "ID", "Name", "Email", "Complaint", "Category", "Priority",
                "Department", "Status", "Created", "Assigned", "Resolved",
                "Resolution", "Rating", "Feedback"
            ])
            st.dataframe(df[["ID", "Name", "Complaint", "Category", "Priority", "Status", "Department"]], use_container_width=True)

            st.markdown("### ⚙️ Update Ticket Status")
            cid = st.number_input("Complaint ID", min_value=1, max_value=int(df["ID"].max()))
            if cid in df["ID"].values:
                curr = df[df["ID"] == cid].iloc[0]
                status_list = ["Submitted", "Assigned", "In Progress", "Resolved"]
                new_s = st.selectbox("Status", status_list, index=status_list.index(curr["Status"]) if curr["Status"] in status_list else 0)
                res_notes = st.text_area("Resolution Notes", value=curr["Resolution"] or "")
                if st.button("Save Ticket Changes"):
                    resolved_time = datetime.now().isoformat() if new_s == "Resolved" else None
                    update_complaint_status(cid, new_s, res_notes, resolved_time)
                    st.success("Record updated successfully!")
                    time.sleep(1)
                    st.rerun()

    # 4. ANALYTICS
    elif page == "📈 Analytics":
        st.markdown("<h1 style='color: #00f2fe;'>📈 Campus Analytics</h1>", unsafe_allow_html=True)
        records = get_complaints()
        if records:
            df = pd.DataFrame(records, columns=[
                "ID", "Name", "Email", "Complaint", "Category", "Priority",
                "Department", "Status", "Created", "Assigned", "Resolved",
                "Resolution", "Rating", "Feedback"
            ])
            c1, c2 = st.columns(2)
            with c1:
                fig1 = px.pie(df, names="Category", title="Category Distribution", hole=0.4)
                st.plotly_chart(fig1, use_container_width=True)
            with c2:
                fig2 = px.bar(df, x="Status", title="Status Distribution", color="Status")
                st.plotly_chart(fig2, use_container_width=True)