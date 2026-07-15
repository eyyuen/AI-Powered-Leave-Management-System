import streamlit as st
import requests
import os
API_URL = os.getenv("API_URL", "http://127.0.0.1:8080")

st.set_page_config(
    page_title="Zone Solutions — Leave Management",
    page_icon="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'><rect width='32' height='32' rx='4' fill='%230f2b4c'/><text x='50%25' y='50%25' dominant-baseline='central' text-anchor='middle' font-family='Georgia,serif' font-size='14' font-weight='700' fill='white'>ZS</text></svg>",
    layout="wide"
)

# ── Custom CSS ───────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
        font-size: 16px;
    }

    /* Hide Streamlit UI chrome completely */
    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }
    header { visibility: hidden; }
    [data-testid="stToolbar"] { display: none !important; }
    [data-testid="stDecoration"] { display: none !important; }
    [data-testid="stStatusWidget"] { display: none !important; }
    .stDeployButton { display: none !important; }
    div[class*="viewerBadge"] { display: none !important; }
    #root > div:first-child { padding-top: 0 !important; }

    .stApp { background-color: #f0f4f9; }

    /* ── Logo ── */
    .zs-logo {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 36px; height: 36px;
        background: white;
        border-radius: 6px;
        font-family: Georgia, serif;
        font-size: 14px;
        font-weight: 700;
        color: #0f2b4c;
        flex-shrink: 0;
    }
    .brand-name {
        font-size: 0.95rem;
        font-weight: 600;
        color: white;
        letter-spacing: 0.01em;
    }
    .brand-sub {
        font-size: 0.65rem;
        color: rgba(255,255,255,0.5);
        letter-spacing: 0.12em;
        text-transform: uppercase;
        margin-top: 1px;
    }

    /* ── Sidebar ── */
    [data-testid="stSidebar"] {
        background: #0f2b4c !important;
        border-right: none;
    }
    [data-testid="stSidebar"] > div {
        background: #0f2b4c !important;
    }
    [data-testid="stSidebar"] * { color: white !important; }
    [data-testid="stSidebar"] hr {
        border-color: rgba(255,255,255,0.1) !important;
        margin: 16px 0 !important;
    }
    [data-testid="stSidebar"] .stRadio label {
        color: rgba(255,255,255,0.75) !important;
        font-size: 0.85rem !important;
    }
    [data-testid="stSidebar"] .stButton > button {
        background: rgba(255,255,255,0.08) !important;
        color: rgba(255,255,255,0.8) !important;
        border: 1px solid rgba(255,255,255,0.15) !important;
        width: 100% !important;
        font-size: 0.82rem !important;
        padding: 6px 12px !important;
    }
    [data-testid="stSidebar"] .stButton > button:hover {
        background: rgba(255,255,255,0.14) !important;
        border-color: rgba(255,255,255,0.25) !important;
    }

    /* ── Main area ── */
    .block-container {
        padding: 2rem 2.5rem !important;
        max-width: 1100px !important;
    }

    /* ── Page header ── */
    .page-header {
        margin-bottom: 24px;
        padding-bottom: 16px;
        border-bottom: 1px solid #dce5f0;
    }
    .page-title {
        font-size: 1.45rem;
        font-weight: 700;
        color: #0f2b4c;
        margin: 0;
    }
    .page-subtitle {
        font-size: 0.92rem;
        color: #64748b;
        margin-top: 4px;
    }

    /* ── Cards ── */
    .info-card {
        background: white;
        border: 1px solid #dce5f0;
        border-radius: 8px;
        padding: 16px 20px;
        margin-bottom: 4px;
    }
    .info-card-label {
        font-size: 0.72rem;
        font-weight: 600;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        color: #94a3b8;
        margin-bottom: 4px;
    }
    .info-card-value {
        font-size: 1.05rem;
        font-weight: 600;
        color: #0f2b4c;
    }
    .info-card-sub {
        font-size: 0.82rem;
        color: #64748b;
        margin-top: 2px;
    }

    /* ── Status badges ── */
    .badge {
        display: inline-block;
        padding: 3px 12px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
        letter-spacing: 0.06em;
        text-transform: uppercase;
    }
    .badge-pending  { background: #fef9c3; color: #854d0e; border: 1px solid #fde68a; }
    .badge-approved { background: #dcfce7; color: #14532d; border: 1px solid #bbf7d0; }
    .badge-rejected { background: #fee2e2; color: #7f1d1d; border: 1px solid #fecaca; }

    /* ── Metric cards ── */
    [data-testid="metric-container"] {
        background: white !important;
        border: 1px solid #dce5f0 !important;
        border-radius: 8px !important;
        padding: 16px 20px !important;
    }
    [data-testid="metric-container"] label {
        color: #64748b !important;
        font-size: 0.8rem !important;
        font-weight: 600 !important;
        letter-spacing: 0.08em !important;
        text-transform: uppercase !important;
    }
    [data-testid="metric-container"] [data-testid="stMetricValue"] {
        color: #0f2b4c !important;
        font-size: 1.6rem !important;
        font-weight: 700 !important;
    }

    /* ── Chat ── */
    .chat-wrap { margin: 16px 0; }
    .chat-user {
        display: flex;
        justify-content: flex-end;
        margin: 10px 0;
    }
    .chat-user-bubble {
        background: #2563eb;
        color: white;
        padding: 12px 18px;
        border-radius: 16px 16px 4px 16px;
        max-width: 72%;
        font-size: 0.95rem;
        line-height: 1.6;
    }
    .chat-assistant {
        display: flex;
        justify-content: flex-start;
        margin: 10px 0;
    }
    .chat-assistant-bubble {
        background: white;
        border: 1px solid #dce5f0;
        color: #1e293b;
        padding: 12px 18px;
        border-radius: 16px 16px 16px 4px;
        max-width: 72%;
        font-size: 0.95rem;
        line-height: 1.6;
    }

    /* ── Forms ── */
    .stTextInput > div > div > input {
        border: 1px solid #dce5f0 !important;
        border-radius: 6px !important;
        font-size: 1rem !important;
        color: #1e293b !important;
        background: white !important;
        padding: 12px 16px !important;
    }
    .stTextInput > div > div > input:focus {
        border-color: #2563eb !important;
        box-shadow: 0 0 0 3px rgba(37,99,235,0.1) !important;
    }
    .stTextInput > label {
        font-size: 0.88rem !important;
        font-weight: 600 !important;
        color: #475569 !important;
        letter-spacing: 0.04em !important;
    }
    .stSelectbox > label {
        font-size: 0.88rem !important;
        font-weight: 600 !important;
        color: #475569 !important;
    }

    /* ── Buttons ── */
    .stButton > button {
        border-radius: 6px !important;
        font-size: 0.92rem !important;
        font-weight: 600 !important;
        padding: 10px 24px !important;
        transition: all 0.15s !important;
    }
    .stButton > button[kind="primary"] {
        background: #2563eb !important;
        border: none !important;
        color: white !important;
    }
    .stButton > button[kind="primary"]:hover {
        background: #1d4ed8 !important;
        box-shadow: 0 4px 12px rgba(37,99,235,0.3) !important;
    }
    .stFormSubmitButton > button {
        background: #2563eb !important;
        color: white !important;
        border: none !important;
        border-radius: 6px !important;
        font-size: 0.85rem !important;
        font-weight: 600 !important;
        padding: 10px 24px !important;
        width: 100% !important;
    }
    .stFormSubmitButton > button:hover {
        background: #1d4ed8 !important;
        box-shadow: 0 4px 12px rgba(37,99,235,0.3) !important;
    }

    /* ── Tabs ── */
    .stTabs [data-baseweb="tab-list"] {
        background: transparent !important;
        gap: 4px !important;
        border-bottom: 2px solid #dce5f0 !important;
    }
    .stTabs [data-baseweb="tab"] {
        font-size: 0.92rem !important;
        font-weight: 500 !important;
        color: #64748b !important;
        padding: 10px 20px !important;
        border-radius: 4px 4px 0 0 !important;
    }
    .stTabs [aria-selected="true"] {
        color: #2563eb !important;
        border-bottom: 2px solid #2563eb !important;
        font-weight: 600 !important;
    }

    /* ── Expanders ── */
    .streamlit-expanderHeader {
        background: white !important;
        border: 1px solid #dce5f0 !important;
        border-radius: 8px !important;
        font-size: 0.95rem !important;
        font-weight: 500 !important;
        color: #1e293b !important;
        padding: 14px 18px !important;
    }
    .streamlit-expanderHeader:hover {
        border-color: #2563eb !important;
        background: #f8faff !important;
    }
    .streamlit-expanderContent {
        border: 1px solid #dce5f0 !important;
        border-top: none !important;
        border-radius: 0 0 8px 8px !important;
        background: #fafbfd !important;
        padding: 20px !important;
    }

    /* ── Alert boxes ── */
    .stSuccess > div {
        background: #f0fdf4 !important;
        border: 1px solid #bbf7d0 !important;
        border-left: 3px solid #16a34a !important;
        border-radius: 6px !important;
        color: #14532d !important;
        font-size: 0.85rem !important;
    }
    .stError > div {
        background: #fff1f2 !important;
        border: 1px solid #fecaca !important;
        border-left: 3px solid #dc2626 !important;
        border-radius: 6px !important;
        font-size: 0.85rem !important;
    }
    .stInfo > div {
        background: #eff6ff !important;
        border: 1px solid #bfdbfe !important;
        border-left: 3px solid #2563eb !important;
        border-radius: 6px !important;
        font-size: 0.85rem !important;
    }
    .stWarning > div {
        background: #fffbeb !important;
        border: 1px solid #fde68a !important;
        border-left: 3px solid #d97706 !important;
        border-radius: 6px !important;
        font-size: 0.85rem !important;
    }

    /* ── Chat input ── */
    .stChatInput > div {
        border: 1px solid #dce5f0 !important;
        border-radius: 8px !important;
        background: white !important;
    }
    .stChatInput > div:focus-within {
        border-color: #2563eb !important;
        box-shadow: 0 0 0 3px rgba(37,99,235,0.1) !important;
    }

    /* ── Login page ── */
    .login-container {
        max-width: 400px;
        margin: 60px auto 0;
    }
    .login-logo-wrap {
        text-align: center;
        margin-bottom: 32px;
    }
    .login-monogram {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 56px; height: 56px;
        background: #0f2b4c;
        border-radius: 12px;
        font-family: Georgia, serif;
        font-size: 22px;
        font-weight: 700;
        color: white;
        margin-bottom: 12px;
    }
    .login-company {
        font-size: 1.15rem;
        font-weight: 700;
        color: #0f2b4c;
    }
    .login-system {
        font-size: 0.75rem;
        color: #94a3b8;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        margin-top: 2px;
    }
    .login-card {
        background: white;
        border: 1px solid #dce5f0;
        border-radius: 10px;
        padding: 32px;
        box-shadow: 0 4px 24px rgba(15,43,76,0.08);
    }
    .login-card-title {
        font-size: 1.15rem;
        font-weight: 700;
        color: #0f2b4c;
        margin-bottom: 4px;
    }
    .login-card-sub {
        font-size: 0.88rem;
        color: #64748b;
        margin-bottom: 24px;
    }
    .demo-hint {
        background: #eff6ff;
        border: 1px solid #bfdbfe;
        border-radius: 6px;
        padding: 14px 18px;
        margin-top: 16px;
        font-size: 0.85rem;
        color: #1e40af;
        line-height: 1.7;
    }

    /* ── Field group ── */
    .field-group {
        background: white;
        border: 1px solid #dce5f0;
        border-radius: 8px;
        padding: 16px 20px;
        margin-bottom: 8px;
    }
    .field-label {
        font-size: 0.75rem;
        font-weight: 600;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        color: #94a3b8;
        margin-bottom: 4px;
    }
    .field-value {
        font-size: 1rem;
        font-weight: 500;
        color: #0f2b4c;
    }

    /* ── Reason box ── */
    .reason-box {
        background: #eff6ff;
        border-left: 3px solid #2563eb;
        border-radius: 0 6px 6px 0;
        padding: 10px 14px;
        font-size: 0.82rem;
        color: #1e40af;
        margin: 12px 0;
    }

    /* ── Summary metrics row ── */
    .metric-row { margin-bottom: 24px; }

    /* ── Divider ── */
    .section-divider {
        border: none;
        border-top: 1px solid #dce5f0;
        margin: 20px 0;
    }

    /* ── Sidebar nav label ── */
    .nav-label {
        font-size: 0.62rem;
        font-weight: 600;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        color: rgba(255,255,255,0.4);
        margin-bottom: 8px;
        padding: 0 4px;
    }
    .nav-active {
        background: rgba(255,255,255,0.1);
        border-radius: 6px;
        padding: 8px 12px;
        font-size: 0.85rem;
        font-weight: 500;
        color: white;
        margin-bottom: 4px;
    }
    .user-block {
        padding: 4px 0 8px;
    }
    .user-name {
        font-size: 1rem;
        font-weight: 600;
        color: white;
    }
    .user-meta {
        font-size: 0.82rem;
        color: rgba(255,255,255,0.55);
        margin-top: 3px;
    }
    .role-pill {
        display: inline-block;
        background: rgba(255,255,255,0.12);
        border: 1px solid rgba(255,255,255,0.2);
        border-radius: 20px;
        padding: 3px 12px;
        font-size: 0.72rem;
        font-weight: 600;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: rgba(255,255,255,0.8);
        margin-top: 8px;
    }
    .nav-active {
        background: rgba(255,255,255,0.1);
        border-radius: 6px;
        padding: 10px 14px;
        font-size: 0.92rem;
        font-weight: 500;
        color: white;
        margin-bottom: 4px;
    }
    .nav-label {
        font-size: 0.68rem;
        font-weight: 600;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        color: rgba(255,255,255,0.4);
        margin-bottom: 8px;
        padding: 0 4px;
    }
</style>
""", unsafe_allow_html=True)


# ── Session state ────────────────────────────────────────────
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "employee" not in st.session_state:
    st.session_state.employee = None
if "assigned_manager" not in st.session_state:
    st.session_state.assigned_manager = None
if "messages" not in st.session_state:
    st.session_state.messages = []
if "page" not in st.session_state:
    st.session_state.page = "employee"


# ══════════════════════════════════════════════════════════════
# LOGIN
# ══════════════════════════════════════════════════════════════
if not st.session_state.logged_in:
    _, col, _ = st.columns([1, 1.2, 1])
    with col:
        st.markdown("""
        <div class="login-logo-wrap">
            <div class="login-monogram">ZS</div>
            <div class="login-company">Zone Solutions</div>
            <div class="login-system">Leave Management System</div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div class="login-card">', unsafe_allow_html=True)
        st.markdown("""
        <div class="login-card-title">Sign In</div>
        <div class="login-card-sub">Enter your Employee ID to continue</div>
        """, unsafe_allow_html=True)

        with st.form("login_form"):
            emp_id_input = st.text_input(
                "Employee ID",
                placeholder="e.g. 1001",
                max_chars=10,
                label_visibility="visible"
            )
            submit = st.form_submit_button("Sign In", use_container_width=True)

            if submit:
                if not emp_id_input.strip().isdigit():
                    st.error("Please enter a valid numeric Employee ID.")
                else:
                    try:
                        response = requests.post(
                            f"{API_URL}/login",
                            json={"employee_id": int(emp_id_input.strip())}
                        )
                        if response.status_code == 200:
                            data = response.json()
                            st.session_state.logged_in = True
                            st.session_state.employee = data["employee"]
                            st.session_state.assigned_manager = data["assigned_manager"]
                            st.rerun()
                        elif response.status_code == 404:
                            st.error(
                                f"Employee ID {emp_id_input} was not found. "
                                "Please check and try again."
                            )
                        else:
                            st.error("Sign in failed. Please try again.")
                    except Exception as e:
                        st.error(f"Unable to connect: {str(e)}")
                        st.info("Ensure the FastAPI server is running on port 8080.")

        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown("""
        <div class="demo-hint">
            <strong>Employee accounts:</strong> 1001 &nbsp;·&nbsp; 1002 &nbsp;·&nbsp;
            1003 &nbsp;·&nbsp; 1004 &nbsp;·&nbsp; 1005<br>
            <strong>Manager accounts:</strong> 2001 &nbsp;·&nbsp; 2002 &nbsp;·&nbsp;
            2003 &nbsp;·&nbsp; 2004 &nbsp;·&nbsp; 2005
        </div>
        """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════
# MAIN APP
# ══════════════════════════════════════════════════════════════
else:
    employee = st.session_state.employee
    manager  = st.session_state.assigned_manager

    # ── Sidebar ──────────────────────────────────────────────
    with st.sidebar:
        st.markdown(f"""
        <div style="display:flex; align-items:center; gap:10px; padding:8px 0 24px;">
            <div class="zs-logo">ZS</div>
            <div>
                <div class="brand-name">Zone Solutions</div>
                <div class="brand-sub">Leave Management</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.divider()

        st.markdown(f"""
        <div class="user-block">
            <div class="user-name">{employee['name']}</div>
            <div class="user-meta">
                ID {employee['employee_id']} &nbsp;·&nbsp; {employee['department']}
            </div>
            <div class="role-pill">{employee['role']}</div>
        </div>
        """, unsafe_allow_html=True)

        st.divider()

        st.markdown('<div class="nav-label">Navigation</div>',
                    unsafe_allow_html=True)

        if employee["role"] == "manager":
            st.session_state.page = "manager"
            st.markdown(
                '<div class="nav-active">Manager Dashboard</div>',
                unsafe_allow_html=True
            )
        else:
            st.session_state.page = "employee"
            st.markdown(
                '<div class="nav-active">Apply for Leave</div>',
                unsafe_allow_html=True
            )

        st.divider()

        if st.button("Sign Out", use_container_width=True):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()

    # ══════════════════════════════════════════════════════════
    # APPLY LEAVE
    # ══════════════════════════════════════════════════════════
    if st.session_state.page == "employee":

        st.markdown("""
        <div class="page-header">
            <div class="page-title">Apply for Leave</div>
            <div class="page-subtitle">
                Describe your request in plain language — the system handles the rest
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Info cards row
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown(f"""
            <div class="info-card">
                <div class="info-card-label">Employee</div>
                <div class="info-card-value">{employee['name']}</div>
                <div class="info-card-sub">ID: {employee['employee_id']}</div>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown(f"""
            <div class="info-card">
                <div class="info-card-label">Department</div>
                <div class="info-card-value">{employee['department']}</div>
            </div>
            """, unsafe_allow_html=True)
        with col3:
            mgr_name = manager['name'] if manager else 'Not assigned'
            st.markdown(f"""
            <div class="info-card">
                <div class="info-card-label">Reporting Manager</div>
                <div class="info-card-value">{mgr_name}</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

        # Chat history
        for msg in st.session_state.messages:
            if msg["role"] == "user":
                st.markdown(f"""
                <div class="chat-user">
                    <div class="chat-user-bubble">{msg['content']}</div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="chat-assistant">
                    <div class="chat-assistant-bubble">{msg['content']}</div>
                </div>
                """, unsafe_allow_html=True)

        # Chat input
        if user_input := st.chat_input(
            "e.g. I need annual leave from 20 to 22 July for a family trip"
        ):
            st.session_state.messages.append(
                {"role": "user", "content": user_input}
            )

            with st.spinner("Processing..."):
                try:
                    response = requests.post(
                        f"{API_URL}/submit-leave",
                        json={
                            "message": user_input,
                            "employee_id": employee["employee_id"]
                        }
                    )
                    data = response.json()

                    if data.get("success"):
                        details  = data["extracted_details"]
                        assigned = data["assigned_manager"]
                        confirm  = data["confirmation_message"]

                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": confirm
                        })
                        st.rerun()

                    else:
                        st.error("Something went wrong. Please try again.")

                except Exception as e:
                    st.error(f"Unable to connect: {str(e)}")

    # ══════════════════════════════════════════════════════════
    # MANAGER DASHBOARD
    # ══════════════════════════════════════════════════════════
    elif st.session_state.page == "manager":

        st.markdown("""
        <div class="page-header">
            <div class="page-title">Manager Dashboard</div>
            <div class="page-subtitle">
                Review and action leave requests for your department
            </div>
        </div>
        """, unsafe_allow_html=True)

        tab1, tab2 = st.tabs(["Pending Requests", "All Requests"])

        # ── Pending ──────────────────────────────────────────
        with tab1:
            try:
                resp    = requests.get(f"{API_URL}/pending-requests")
                pending = resp.json().get("requests", [])

                if not pending:
                    st.markdown("""
                    <div style="background:white; border:1px solid #dce5f0;
                                border-radius:8px; padding:48px;
                                text-align:center; color:#94a3b8;">
                        <div style="font-size:1.5rem; margin-bottom:8px;">
                            No pending requests
                        </div>
                        <div style="font-size:0.82rem;">
                            All leave requests have been actioned
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(
                        f"<div style='font-size:0.82rem; color:#64748b; "
                        f"margin-bottom:16px;'>"
                        f"{len(pending)} request(s) awaiting action"
                        f"</div>",
                        unsafe_allow_html=True
                    )

                    for r in pending:
                        with st.expander(
                            f"#{r['id']}  |  {r['employee_name']}  |  "
                            f"{r['leave_type'].capitalize()}  |  "
                            f"{r['start_date']} to {r['end_date']}  |  "
                            f"{r['duration_days']} day(s)"
                        ):
                            col1, col2 = st.columns(2)
                            with col1:
                                st.markdown(f"""
                                <div class="field-label">Employee</div>
                                <div class="field-value" style="margin-bottom:14px;">
                                    {r['employee_name']}
                                    <span style="color:#94a3b8; font-size:0.78rem;">
                                        &nbsp;ID {r['employee_id']}
                                    </span>
                                </div>
                                <div class="field-label">Department</div>
                                <div class="field-value" style="margin-bottom:14px;">
                                    {r['department']}
                                </div>
                                <div class="field-label">Leave Type</div>
                                <div class="field-value">
                                    {r['leave_type'].capitalize()}
                                </div>
                                """, unsafe_allow_html=True)
                            with col2:
                                st.markdown(f"""
                                <div class="field-label">Period</div>
                                <div class="field-value" style="margin-bottom:14px;">
                                    {r['start_date']} &rarr; {r['end_date']}
                                </div>
                                <div class="field-label">Duration</div>
                                <div class="field-value" style="margin-bottom:14px;">
                                    {r['duration_days']} day(s)
                                </div>
                                <div class="field-label">Submitted</div>
                                <div class="field-value">{r['submitted_at']}</div>
                                """, unsafe_allow_html=True)

                            if r['reason'] and r['reason'] != "Not specified":
                                st.markdown(f"""
                                <div class="reason-box">
                                    <strong>Reason:</strong> {r['reason']}
                                </div>
                                """, unsafe_allow_html=True)

                            st.markdown(
                                "<div style='height:12px'></div>",
                                unsafe_allow_html=True
                            )
                            ca, cr, _ = st.columns([1, 1, 4])
                            with ca:
                                if st.button(
                                    "Approve",
                                    key=f"approve_{r['id']}",
                                    type="primary"
                                ):
                                    res = requests.post(
                                        f"{API_URL}/approve/{r['id']}",
                                        json={"manager_note": ""}
                                    )
                                    if res.json().get("success"):
                                        st.success(
                                            f"Approved. "
                                            f"{r['employee_name']} has been notified."
                                        )
                                        st.rerun()
                            with cr:
                                if st.button(
                                    "Reject",
                                    key=f"reject_{r['id']}"
                                ):
                                    res = requests.post(
                                        f"{API_URL}/reject/{r['id']}",
                                        json={"manager_note": ""}
                                    )
                                    if res.json().get("success"):
                                        st.error(
                                            f"Rejected. "
                                            f"{r['employee_name']} has been notified."
                                        )
                                        st.rerun()

            except Exception as e:
                st.error(f"Could not load requests: {str(e)}")

        # ── All requests ─────────────────────────────────────
        with tab2:
            try:
                resp     = requests.get(f"{API_URL}/all-requests")
                all_reqs = resp.json().get("requests", [])

                if not all_reqs:
                    st.info("No requests on record.")
                else:
                    total    = len(all_reqs)
                    approved = sum(1 for r in all_reqs if r["status"] == "approved")
                    rejected = sum(1 for r in all_reqs if r["status"] == "rejected")
                    pending  = sum(1 for r in all_reqs if r["status"] == "pending")

                    c1, c2, c3, c4 = st.columns(4)
                    c1.metric("Total",    total)
                    c2.metric("Approved", approved)
                    c3.metric("Rejected", rejected)
                    c4.metric("Pending",  pending)

                    st.markdown(
                        "<div style='height:20px'></div>",
                        unsafe_allow_html=True
                    )

                    for r in all_reqs:
                        with st.expander(
                            f"#{r['id']}  |  {r['employee_name']}  |  "
                            f"{r['leave_type'].capitalize()}  |  "
                            f"{r['start_date']} to {r['end_date']}  |  "
                            f"{r['status'].upper()}"
                        ):
                            col1, col2 = st.columns(2)
                            with col1:
                                st.markdown(f"""
                                <div class="field-label">Employee</div>
                                <div class="field-value" style="margin-bottom:14px;">
                                    {r['employee_name']}
                                    <span style="color:#94a3b8; font-size:0.78rem;">
                                        &nbsp;ID {r['employee_id']}
                                    </span>
                                </div>
                                <div class="field-label">Department</div>
                                <div class="field-value" style="margin-bottom:14px;">
                                    {r['department']}
                                </div>
                                <div class="field-label">Reporting Manager</div>
                                <div class="field-value">{r['manager_name']}</div>
                                """, unsafe_allow_html=True)
                            with col2:
                                st.markdown(f"""
                                <div class="field-label">Period</div>
                                <div class="field-value" style="margin-bottom:14px;">
                                    {r['start_date']} &rarr; {r['end_date']}
                                </div>
                                <div class="field-label">Duration</div>
                                <div class="field-value" style="margin-bottom:14px;">
                                    {r['duration_days']} day(s)
                                </div>
                                <div class="field-label">Status</div>
                                <div style="margin-top:4px;">
                                    <span class="badge badge-{r['status']}">
                                        {r['status']}
                                    </span>
                                </div>
                                """, unsafe_allow_html=True)

            except Exception as e:
                st.error(f"Could not load requests: {str(e)}")