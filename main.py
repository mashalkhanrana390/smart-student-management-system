
import streamlit as st

st.set_page_config(
    page_title="Smart Student Management",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CUSTOM CSS
st.markdown("""
<style>
.stApp {
    background: #0B1120;
    color: #F1F5F9;
}

[data-testid="stSidebar"] {
    background: #111C30;
    border-right: 1px solid #24344F;
}

[data-testid="stSidebar"] h1 {
    color: #38BDF8;
}

.main-title {
    color: #F8FAFC;
    font-size: 34px;
    font-weight: 800;
}

.subtitle {
    color: #94A3B8;
    font-size: 15px;
}

.stat-card {
    background: linear-gradient(135deg, #172943, #102038);
    border: 1px solid #294565;
    border-radius: 14px;
    padding: 22px;
    min-height: 125px;
}

.stat-title {
    color: #94A3B8;
    font-size: 14px;
}

.stat-value {
    color: #38BDF8;
    font-size: 30px;
    font-weight: bold;
    margin-top: 10px;
}

.panel {
    background: #111C30;
    border: 1px solid #263B59;
    border-radius: 14px;
    padding: 22px;
}

.stButton button {
    background: #0284C7;
    color: white;
    border: none;
    border-radius: 9px;
    font-weight: 600;
}

.stButton button:hover {
    background: #0369A1;
    color: white;
    border: none;
}

h1, h2, h3 {
    color: #F8FAFC;
}
</style>
""", unsafe_allow_html=True)

# SIDEBAR
with st.sidebar:
    st.markdown("# 🎓 Mashal Uni")
    st.caption("STUDENT MANAGEMENT SYSTEM")
    st.divider()

    menu = st.radio(
        "MAIN MENU",
        [
            "Dashboard",
            "Students",
            "Subjects",
            "Attendance",
            "Results",
            "Reports",
            "Settings"
        ]
    )

    st.divider()
    st.markdown("### 👨‍💻 Developer")
    st.write("Mashal Khan")
    st.caption("AI Student | Python Developer")

# HEADER
st.markdown(
    '<div class="main-title">Smart Student Management</div>',
    unsafe_allow_html=True
)
st.markdown(
    '<div class="subtitle">University Management Dashboard | Academic Session 2026</div>',
    unsafe_allow_html=True
)

st.divider()

# DASHBOARD
if menu == "Dashboard":

    st.subheader("📊 Dashboard Overview")
    st.caption("Welcome back! Here is your academic overview.")

    c1, c2, c3, c4 = st.columns(4)

    cards = [
        ("👨‍🎓 Total Students", "0"),
        ("📚 Total Subjects", "0"),
        ("📅 Attendance", "0%"),
        ("📝 Results", "0")
    ]

    for col, (title, value) in zip([c1, c2, c3, c4], cards):
        with col:
            st.markdown(f"""
            <div class="stat-card">
                <div class="stat-title">{title}</div>
                <div class="stat-value">{value}</div>
            </div>
            """, unsafe_allow_html=True)

    st.write("")

    left, right = st.columns([2, 1])

    with left:
        st.markdown("""
        <div class="panel">
            <h3>📈 Academic Performance</h3>
            <p style="color:#94A3B8">
                Your academic analytics will appear here.
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.write("")
        st.info("Student performance charts will be added in the analytics module.")

    with right:
        st.markdown("""
        <div class="panel">
            <h3>⚡ Quick Actions</h3>
            <p style="color:#94A3B8">
                Manage your university records.
            </p>
        </div>
        """, unsafe_allow_html=True)

        if st.button("👨‍🎓 Manage Students", use_container_width=True):
            st.session_state["selected_menu"] = "Students"
            st.rerun()

        if st.button("📚 Manage Subjects", use_container_width=True):
            st.session_state["selected_menu"] = "Subjects"
            st.rerun()

    st.divider()
    st.caption("© 2026 Smart Student Management System | Developed by Mashal Khan")

# OTHER PAGES
elif menu == "Students":
    st.header("👨‍🎓 Student Management")
    st.info("Student registration and management module.")

elif menu == "Subjects":
    st.header("📚 Subject Management")
    st.info("Subject management module.")

elif menu == "Attendance":
    st.header("📅 Attendance Management")
    st.info("Attendance tracking module.")

elif menu == "Results":
    st.header("📝 Results Management")
    st.info("Student marks and grades module.")

elif menu == "Reports":
    st.header("📊 Academic Reports")
    st.info("Excel and PDF reports module.")

elif menu == "Settings":
    st.header("⚙️ Settings")
    st.write("Application settings.")
