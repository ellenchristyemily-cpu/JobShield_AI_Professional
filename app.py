import os
import sys
import hmac
import json
from io import BytesIO
from datetime import datetime
import pandas as pd
import streamlit as st

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODULES_DIR = os.path.join(BASE_DIR, "modules")
if MODULES_DIR not in sys.path:
    sys.path.insert(0, MODULES_DIR)

from auth import create_users_table, register_user, login_user, get_total_users
from history import create_history_table, save_history, get_history, get_all_history, check_duplicate_job
from scam_detector import detect_scam
from ml_detector import predict_job
from file_analyzer import extract_text, FileAnalysisError
from url_analyzer import inspect_url, URLAnalysisError
from unified_analyzer import analyze_text

st.set_page_config(
    page_title="JobShield AI | Job Scam Detection",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

os.makedirs(os.path.join(BASE_DIR, "database"), exist_ok=True)
create_users_table()
create_history_table()

# --------------------------- Design system ---------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@500;600;700;800&display=swap');
:root { --navy:#10264f; --blue:#155eef; --blue2:#0788f9; --cyan:#18b9e8; --ink:#172b4d; --muted:#64748b; --line:#dce7f5; --pale:#f3f8ff; }
html, body, [class*="css"] { font-family:'DM Sans',sans-serif; color:var(--ink); }
.stApp { background:linear-gradient(180deg,#f8fbff 0%,#ffffff 48%,#f5f9ff 100%); }
[data-testid="stHeader"] { background:rgba(255,255,255,.88); }
.block-container { max-width:1440px; padding-top:1.3rem; padding-bottom:3rem; }
h1,h2,h3 { font-family:'Manrope',sans-serif !important; color:var(--navy); letter-spacing:-.035em; }
h1 { font-weight:800 !important; }
p, label, .stMarkdown { color:#334563; }
[data-testid="stSidebar"] { background:#f4f8ff; border-right:1px solid #e4edf8; }
[data-testid="stSidebar"] * { color:#17335f; }
div[data-testid="stMetric"] { background:white; border:1px solid var(--line); padding:18px 20px; border-radius:18px; box-shadow:0 7px 24px rgba(21,63,120,.06); }
div[data-testid="stMetricLabel"] { color:#60738f; font-weight:600; }
div[data-testid="stMetricValue"] { color:#123d83; font-family:'Manrope',sans-serif; }
.stButton > button, .stDownloadButton > button { border:0; border-radius:12px; min-height:2.8rem; font-weight:700; color:white; background:linear-gradient(100deg,#0759e8,#079de9); box-shadow:0 7px 16px rgba(21,94,239,.18); transition:.18s ease; }
.stButton > button:hover, .stDownloadButton > button:hover { color:white; transform:translateY(-1px); box-shadow:0 10px 22px rgba(21,94,239,.24); }
.stTextInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] { border-radius:12px !important; border-color:#d6e2f1 !important; background:#fff !important; }
.stTextInput input:focus, .stTextArea textarea:focus { border-color:#4388f5 !important; box-shadow:0 0 0 3px rgba(21,94,239,.1) !important; }
div[data-testid="stExpander"] { border:1px solid var(--line); border-radius:14px; background:#fff; }
hr { border-color:#e4edf8; }
.brandbar { display:flex; align-items:center; justify-content:space-between; padding:13px 20px; background:rgba(255,255,255,.92); border:1px solid #e5edf8; border-radius:18px; box-shadow:0 8px 28px rgba(20,58,110,.06); margin-bottom:22px; }
.brand { display:flex; align-items:center; gap:11px; color:#102b59; font-family:'Manrope',sans-serif; font-weight:800; font-size:1.25rem; }
.brandmark { display:grid; place-items:center; width:43px; height:43px; border-radius:13px; color:white; font-size:1.35rem; background:linear-gradient(145deg,#0b5be7,#10b7e8); box-shadow:0 6px 14px rgba(21,94,239,.22); }
.brand small { display:block; color:#72839b; font:500 .72rem 'DM Sans',sans-serif; letter-spacing:.02em; }
.hero { padding:28px 28px 24px; border-radius:22px; background:linear-gradient(120deg,#edf6ff,#ffffff 68%,#eaf7ff); border:1px solid #dceafb; margin-bottom:20px; }
.eyebrow { display:inline-block; padding:7px 12px; border-radius:30px; background:#e0efff; color:#0758ce; font-size:.8rem; font-weight:800; margin-bottom:12px; }
.hero-title { color:#10264f; font:800 clamp(2rem,4vw,3.6rem)/1.08 'Manrope',sans-serif; letter-spacing:-.055em; margin:0 0 12px; }
.hero-title span { color:#1266e8; }
.hero-copy { font-size:1.04rem; line-height:1.65; color:#536984; max-width:680px; }
.feature-chip {
    display: flex;
    align-items: center;
    gap: 16px;
    padding: 16px 18px;
    margin: 11px 0;
    background: linear-gradient(120deg, #ffffff, #f8fbff);
    border: 1px solid #dce8fa;
    border-radius: 17px;
    box-shadow: 0 5px 16px rgba(21, 63, 120, 0.045);
    transition: all 0.25s ease;
}

.feature-chip:hover {
    transform: translateY(-3px);
    border-color: #8dbaff;
    box-shadow: 0 10px 25px rgba(21, 94, 239, 0.12);
}

.feature-icon {
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    width: 54px;
    height: 54px;
    border-radius: 16px;
    background: linear-gradient(145deg, #e8f1ff, #cfe2ff);
    border: 1px solid #c5dcff;
    box-shadow: 0 5px 13px rgba(21, 94, 239, 0.10);
}

.feature-icon svg {
    width: 29px;
    height: 29px;
    stroke: #155eef;
    stroke-width: 1.8;
    fill: none;
    stroke-linecap: round;
    stroke-linejoin: round;
}

.feature-content {
    display: flex;
    flex-direction: column;
    gap: 5px;
}

.feature-chip b {
    color: #17345f;
    font-size: 1rem;
    font-weight: 800;
}

.feature-chip small {
    color: #71819a;
    font-size: 0.84rem;
    line-height: 1.5;
}
.login-card { background:#fff; border:1px solid #dce7f5; border-radius:22px; padding:25px 25px 20px; box-shadow:0 15px 40px rgba(21,63,120,.10); }
.login-heading { text-align:center; color:#10264f; font:800 1.65rem 'Manrope',sans-serif; margin-bottom:3px; }
.login-sub { text-align:center; color:#71819a; margin-bottom:20px; }
.section-kicker { color:#1764d9; font-weight:800; font-size:.78rem; text-transform:uppercase; letter-spacing:.08em; }
.panel { padding:19px; border:1px solid var(--line); border-radius:17px; background:#fff; box-shadow:0 6px 20px rgba(20,58,110,.04); }
.panel-soft { padding:18px; border:1px solid #dceafb; border-radius:17px; background:linear-gradient(135deg,#f0f7ff,#fff); }
.status-safe { border-left:5px solid #10a66a; background:#effbf5; padding:13px 16px; border-radius:12px; }
.status-warn { border-left:5px solid #e69a16; background:#fff8e9; padding:13px 16px; border-radius:12px; }
.status-danger { border-left:5px solid #e34d59; background:#fff1f2; padding:13px 16px; border-radius:12px; }
.footer-note { color:#8190a6; font-size:.78rem; text-align:center; padding:20px 0 4px; }
div[data-testid="stProgressBar"] > div > div { background:linear-gradient(90deg,#08a9e8,#155eef); }
</style>
""", unsafe_allow_html=True)

# --------------------------- Session state ---------------------------
defaults = {
    "logged_in": False,
    "admin_logged_in": False,
    "username": "",
    "analysis_result": None,
    "active_page": "Job Analysis",
}
for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

def brand_header():
    st.markdown("""
    <div class="brandbar">
      <div class="brand"><div class="brandmark">🛡️</div><div>JobShield AI<small>Detect • Protect • Get Safe</small></div></div>
      <div style="color:#647b9b;font-size:.88rem;font-weight:600;">AI-POWERED JOB SAFETY PLATFORM</div>
    </div>
    """, unsafe_allow_html=True)

def risk_class(risk):
    return {"High Risk":"status-danger", "Medium Risk":"status-warn", "Low Risk":"status-safe"}.get(risk, "panel")

def report_text(result):
    reasons = result.get("reasons") or ["No listed indicators were detected by the current rule set."]
    return (
        "JOBSHIELD AI - JOB ADVERTISEMENT SCREENING REPORT\n"
        + "=" * 58 + "\n"
        + f"Generated: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}\n"
        + f"ML screening result: {result['ml_result']}\n"
        + f"Estimated fake-job probability: {result['fake_probability']}%\n"
        + f"Rule-based indicator score: {result['score']}/100\n"
        + f"Rule-based risk level: {result['risk']}\n\n"
        + "DETECTED INDICATORS\n"
        + "\n".join(f"- {reason}" for reason in reasons)
        + "\n\nJOB ADVERTISEMENT\n" + result["job_description"]
        + "\n\nIMPORTANT: This automated screening is not proof of fraud or a guarantee "
          "that a job is genuine. Verify the employer through independently found official channels. "
          "Never pay to obtain a job.\n"
    )

def get_admin_credentials():
    try:
        return st.secrets.get("admin_email", ""), st.secrets.get("admin_password", "")
    except Exception:
        return "", ""

# --------------------------- Landing / authentication ---------------------------
if not st.session_state.logged_in and not st.session_state.admin_logged_in:
    brand_header()
    left, right = st.columns([1.12, .88], gap="large")
    with left:
        login_brand_path = os.path.join(
            BASE_DIR,
            "assets",
            "JobShield AI Login Brand Panel.png"
        )

        if os.path.exists(login_brand_path):
            st.image(login_brand_path, use_container_width=True)
        else:
            st.error("Login brand panel image not found.")

    with right:
        st.markdown('<div class="login-card"><div style="text-align:center;font-size:2.6rem;">🛡️</div><div class="login-heading">Welcome Back!</div><div class="login-sub">Sign in to access your secure workspace</div></div>', unsafe_allow_html=True)
        page = st.radio("Account access", ["Login", "Register", "Admin Login"], horizontal=True, label_visibility="collapsed")
        if page == "Login":
            with st.form("user_login_form"):
                email = st.text_input("Email Address", placeholder="name@example.com")
                password = st.text_input("Password", type="password", placeholder="Enter your password")
                submitted = st.form_submit_button("Login Securely", use_container_width=True)
            if submitted:
                if login_user(email.strip(), password):
                    st.session_state.logged_in = True
                    # Keep the existing app's history key convention (email).
                    st.session_state.username = email.strip()
                    st.session_state.analysis_result = None
                    st.rerun()
                else:
                    st.error("Invalid email or password. Please try again.")
            st.caption("Use the account you previously registered in this project.")
        elif page == "Register":
            with st.form("register_form"):
                username = st.text_input("Username", placeholder="Choose a username")
                email = st.text_input("Email Address", placeholder="name@example.com")
                password = st.text_input("Password", type="password", help="Use at least 8 characters.")
                confirm = st.text_input("Confirm Password", type="password")
                submitted = st.form_submit_button("Create Account", use_container_width=True)
            if submitted:
                if not username.strip() or not email.strip() or not password:
                    st.warning("Please complete all required fields.")
                elif "@" not in email or "." not in email.split("@")[-1]:
                    st.warning("Please enter a valid email address.")
                elif len(password) < 8:
                    st.warning("Password must contain at least 8 characters.")
                elif password != confirm:
                    st.error("Passwords do not match.")
                elif register_user(username.strip(), email.strip().lower(), password):
                    st.success("Account created successfully. Please log in.")
                else:
                    st.error("That username or email is already registered.")
        else:
            with st.form("admin_login_form"):
                admin_email = st.text_input("Administrator Email")
                admin_password = st.text_input("Administrator Password", type="password")
                submitted = st.form_submit_button("Access Admin Dashboard", use_container_width=True)
            if submitted:
                configured_email, configured_password = get_admin_credentials()
                if not configured_email or not configured_password:
                    st.error("Admin credentials are not configured. Add admin_email and admin_password to .streamlit/secrets.toml.")
                elif hmac.compare_digest(admin_email.strip().lower(), str(configured_email).strip().lower()) and hmac.compare_digest(admin_password, str(configured_password)):
                    st.session_state.admin_logged_in = True
                    st.rerun()
                else:
                    st.error("Invalid administrator credentials.")
        st.markdown('<div class="footer-note">🔒 Your security is our priority · Passwords are handled by the existing local authentication module</div>', unsafe_allow_html=True)

# --------------------------- Admin workspace ---------------------------
elif st.session_state.admin_logged_in:
    brand_header()
    top1, top2 = st.columns([4,1])
    with top1:
        st.markdown("## Administrator Dashboard")
        st.caption("System-wide screening activity and report exports")
    with top2:
        if st.button("Logout", use_container_width=True, key="admin_logout"):
            st.session_state.admin_logged_in = False
            st.rerun()
    records = get_all_history()
    total_users = get_total_users()
    total = len(records)
    fake = sum(1 for r in records if r[3] == "Potentially Fake Job")
    genuine = sum(1 for r in records if r[3] == "Likely Genuine Job")
    high = sum(1 for r in records if r[6] == "High Risk")
    medium = sum(1 for r in records if r[6] == "Medium Risk")
    low = sum(1 for r in records if r[6] == "Low Risk")
    m1,m2,m3,m4 = st.columns(4)
    m1.metric("Registered users", total_users)
    m2.metric("Total analyses", total)
    m3.metric("Potentially fake", fake)
    m4.metric("Likely genuine", genuine)
    st.markdown("### Risk overview")
    r1,r2,r3 = st.columns(3)
    r1.metric("High risk", high)
    r2.metric("Medium risk", medium)
    r3.metric("Low risk", low)
    if records:
        c1,c2 = st.columns(2)
        with c1:
            st.markdown('<div class="panel">**Prediction distribution**</div>', unsafe_allow_html=True)
            st.bar_chart(pd.DataFrame({"Count":[fake,genuine]}, index=["Potentially fake","Likely genuine"]))
        with c2:
            st.markdown('<div class="panel">**Rule-based risk distribution**</div>', unsafe_allow_html=True)
            st.bar_chart(pd.DataFrame({"Count":[high,medium,low]}, index=["High","Medium","Low"]))
        st.markdown("### Recent prediction activity")
        df = pd.DataFrame(records, columns=["Analysis ID","Username","Job Advertisement","ML Prediction","Fake Probability","Risk Score","Risk Level","Analysis Date"])
        st.dataframe(df.drop(columns=["Job Advertisement"]).head(20), use_container_width=True, hide_index=True)
        st.markdown("### Export system reports")
        csv = df.to_csv(index=False).encode("utf-8-sig")
        e1,e2 = st.columns(2)
        with e1:
            st.download_button("Download CSV report", csv, "jobshield_admin_report.csv", "text/csv", use_container_width=True)
        with e2:
            buffer = BytesIO()
            with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
                df.to_excel(writer, sheet_name="Prediction Records", index=False)
                pd.DataFrame({"Prediction":["Potentially Fake","Likely Genuine"],"Count":[fake,genuine]}).to_excel(writer, sheet_name="Job Statistics", index=False)
                pd.DataFrame({"Risk":["High","Medium","Low"],"Count":[high,medium,low]}).to_excel(writer, sheet_name="Risk Statistics", index=False)
            st.download_button("Download Excel report", buffer.getvalue(), "jobshield_admin_report.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", use_container_width=True)
        with st.expander("Search prediction records"):
            query = st.text_input("Search username or advertisement")
            filtered = df[df.astype(str).apply(lambda col: col.str.contains(query, case=False, na=False)).any(axis=1)] if query else df
            st.dataframe(filtered, use_container_width=True, hide_index=True)
    else:
        st.info("No analyses have been saved yet. Dashboard charts will appear after the first job screening.")
    st.caption("Statistics are calculated from saved records. Automated screening results are not proof of fraud.")

# --------------------------- User workspace ---------------------------
else:
    brand_header()
    user_email = st.session_state.username
    with st.sidebar:
        st.markdown("### 🛡️ JobShield AI")
        st.caption("Your job-safety workspace")
        st.markdown(f"**Signed in as**  \n{user_email}")
        page = st.radio("Workspace", ["Job Analysis", "Upload & File Analysis", "URL Scanner", "Bulk Analysis", "AI Safety Assistant", "Prediction History", "Compare Jobs", "Safety Guide"], label_visibility="collapsed")
        st.divider()
        st.caption("Keep your personal information safe. Never pay a fee to obtain a job.")
        if st.button("Logout", use_container_width=True, key="user_logout"):
            st.session_state.logged_in = False
            st.session_state.username = ""
            st.session_state.analysis_result = None
            st.rerun()
    st.markdown(f"## Welcome to your workspace")
    st.caption("Review job advertisements carefully before responding to an employer.")

    if page == "Job Analysis":
        st.markdown("### Analyse a job advertisement")
        st.markdown('<div class="panel-soft">Paste the full job description. The system combines the trained ML model with a transparent keyword-based indicator check.</div>', unsafe_allow_html=True)
        job_text = st.text_area("Job advertisement", height=220, placeholder="Paste the job title, company details, salary, requirements, contact details and application instructions here...")
        a1,a2 = st.columns([1,3])
        with a1:
            analyse = st.button("Analyse Advertisement", use_container_width=True)
        with a2:
            st.caption("Tip: Include the complete message so the screening has more context.")
        if analyse:
            if len(job_text.strip()) < 30:
                st.warning("Please enter a little more detail (at least 30 characters) for screening.")
            else:
                try:
                    ml_result, probability = predict_job(job_text.strip())
                    score, risk, reasons = detect_scam(job_text.strip())
                    duplicate = check_duplicate_job(
    job_text.strip(),
    username=user_email
)
                    if not duplicate:
                        save_history(user_email, job_text.strip(), ml_result, probability, score, risk)
                    st.session_state.analysis_result = {
                        "job_description": job_text.strip(),
                        "ml_result": ml_result,
                        "fake_probability": probability,
                        "score": score,
                        "risk": risk,
                        "reasons": reasons,
                        "duplicate": duplicate,
                    }
                    if duplicate:
                        st.info("This advertisement matches a previously saved advertisement. The new screening is shown but was not saved again.")
                    else:
                        st.success("Screening completed and saved to your history.")
                except FileNotFoundError as exc:
                    st.error(str(exc))
                except Exception as exc:
                    st.error(f"Analysis could not be completed: {exc}")

        result = st.session_state.analysis_result
        if result:
            st.divider()
            st.markdown("### Screening result")
            left,right = st.columns([1.15,.85])
            with left:
                if result["ml_result"] == "Potentially Fake Job":
                    st.markdown('<div class="status-danger"><b>⚠️ Potentially Fake Job</b><br>Machine-learning model flagged this advertisement for further verification.</div>', unsafe_allow_html=True)
                else:
                    st.markdown('<div class="status-safe"><b>✓ Likely Genuine Job</b><br>The model did not classify this advertisement as fake. This does not confirm the employer is genuine.</div>', unsafe_allow_html=True)
                st.markdown("#### Detected warning indicators")
                if result["reasons"]:
                    for reason in result["reasons"]:
                        st.warning(reason)
                else:
                    st.success("No indicators from the current rule list were detected.")
            with right:
                st.metric("Estimated fake-job probability", f'{result["fake_probability"]}%')
                st.progress(max(0,min(100,int(float(result["fake_probability"])))))
                st.metric("Rule-based indicator score", f'{result["score"]}/100')
                st.markdown(f'<div class="{risk_class(result["risk"])}"><b>{result["risk"]}</b><br>Based on the number of configured keyword indicators found.</div>', unsafe_allow_html=True)
            st.markdown("#### Job safety checklist")
            checks = [
                "I found the employer's official website independently.",
                "The email domain matches the employer's official domain.",
                "I checked the job on the employer's official careers page.",
                "No one has asked me to pay a registration, training or equipment fee.",
                "I have not shared banking details, OTPs or identity documents with an unverified contact.",
            ]
            checklist_cols = st.columns(2)
            for idx, item in enumerate(checks):
                with checklist_cols[idx % 2]:
                    st.checkbox(item, key=f"check_{idx}_{hash(result['job_description'])}")
            st.download_button("Download this screening report (.txt)", report_text(result), "jobshield_screening_report.txt", "text/plain", use_container_width=False)
            st.caption("Important: This is an automated preliminary screening result, not proof of fraud or a guarantee that a job is genuine. Independently contact the employer using details from its official website.")

    elif page == "Upload & File Analysis":
        st.markdown("### Multi-format upload and analysis")
        st.caption("Extracts readable content from supported files, then screens the extracted text using the existing rule engine and ML model when available.")
        uploaded = st.file_uploader("Upload job advertisement, offer letter, screenshot, spreadsheet, audio or video", type=["txt","md","pdf","docx","xlsx","xls","csv","png","jpg","jpeg","webp","bmp","mp3","wav","m4a","mp4","mov","avi","mkv"], accept_multiple_files=True, help="Maximum 25 MB per file. Files are processed in memory and are not stored by this module.")
        use_ocr = st.checkbox("Enable image OCR (requires Tesseract installed on this computer)", value=True)
        use_transcription = st.checkbox("Enable local audio/video transcription (requires Whisper + FFmpeg)", value=False)
        if uploaded and st.button("Extract and analyse uploaded files", type="primary"):
            for item in uploaded:
                st.markdown(f"#### {item.name}")
                try:
                    extracted = extract_text(item.name, item.getvalue(), enable_ocr=use_ocr, enable_transcription=use_transcription)
                    st.caption(f"Extraction: {extracted['method']} · {extracted['bytes']:,} bytes")
                    for note in extracted['notes']:
                        st.info(note)
                    if extracted['text']:
                        with st.expander("View extracted text"):
                            st.text(extracted['text'][:20000])
                        if len(extracted['text']) >= 20:
                            result = analyze_text(extracted['text'])
                            c1,c2,c3=st.columns(3)
                            c1.metric("Rule risk", result['risk'])
                            c2.metric("Rule score", f"{result['rule_score']}/100")
                            c3.metric("ML fake probability", f"{result['fake_probability']}%" if result['ml_available'] else "Unavailable")
                            if result['ml_result']: st.write("**ML screening:**", result['ml_result'])
                            for reason in result['reasons']: st.warning(reason)
                            st.download_button("Download JSON analysis", json.dumps({'file':item.name,'extraction':{k:v for k,v in extracted.items() if k!='text'},'analysis':result},ensure_ascii=False,indent=2), file_name=f"{item.name}.jobshield-report.json", mime="application/json", key=f"report_{item.name}_{len(item.getvalue())}")
                            if not check_duplicate_job(extracted['text']):
                                save_history(user_email, extracted['text'], result.get('ml_result') or 'ML unavailable', result.get('fake_probability') or 0, result['rule_score'], result['risk'])
                        else:
                            st.warning("Not enough extracted text for reliable screening.")
                except FileAnalysisError as exc:
                    st.error(str(exc))
        st.info("Supported extraction: TXT, MD, PDF, DOCX, XLSX, XLS, CSV and images. Audio/video transcription is optional. Legacy DOC is not accepted; convert it to DOCX first.")

    elif page == "URL Scanner":
        st.markdown("### Website and job-link screening")
        target_url=st.text_input("Job advertisement or company website URL", placeholder="https://example.com/careers/job")
        st.caption("Live website fetching is disabled in this secure offline-first build. Only URL/domain indicators are inspected.")
        if st.button("Inspect URL", type="primary"):
            try:
                info=inspect_url(target_url,fetch=False)
                st.write("**Hostname:**",info['hostname'])
                st.write("**Page title:**",info['title'] or "Not available")
                st.write("**HTTP status:**",info['status_code'] if info['status_code'] is not None else "Not fetched")
                for flag in info['flags']: st.warning(flag)
                for note in info['notes']: st.info(note)
                st.download_button("Download URL inspection report",json.dumps(info,ensure_ascii=False,indent=2),file_name="jobshield_url_report.json",mime="application/json")
            except URLAnalysisError as exc: st.error(str(exc))
        st.caption("Safety: internal/private network destinations and embedded credentials are blocked. This is not a malware, domain-age, or global reputation service.")

    elif page == "Bulk Analysis":
        st.markdown("### Bulk job screening")
        st.caption("Upload a CSV containing a column with job description text. Each row is screened independently.")
        batch=st.file_uploader("Upload CSV",type=["csv"],key="bulk_csv")
        if batch:
            try:
                frame=pd.read_csv(batch)
                if frame.empty: st.warning("The CSV has no data rows.")
                else:
                    chosen=st.selectbox("Choose job-description column",list(frame.columns),key="bulk_col")
                    if st.button("Run bulk screening",type="primary"):
                        output=[]
                        for idx,value in frame[chosen].fillna("").astype(str).items():
                            if len(value.strip())<20: continue
                            result=analyze_text(value)
                            output.append({'row':int(idx)+1,'ml_result':result['ml_result'] or 'Unavailable','fake_probability':result['fake_probability'],'rule_score':result['rule_score'],'risk':result['risk'],'indicators':' | '.join(result['reasons'])})
                        if output:
                            out=pd.DataFrame(output)
                            st.dataframe(out,use_container_width=True,hide_index=True)
                            st.download_button("Download bulk results CSV",out.to_csv(index=False).encode('utf-8-sig'),file_name="jobshield_bulk_results.csv",mime="text/csv")
                        else: st.info("No rows contained enough text to analyse.")
            except Exception as exc: st.error(f"Bulk analysis failed: {exc}")

    elif page == "AI Safety Assistant":
        st.markdown("### Job safety assistant")
        st.caption("Free offline guidance based on built-in safety rules. This is not a generative AI chatbot or legal advice.")
        question=st.text_input("Ask a job-safety question",placeholder="Should I pay a registration fee?")
        if st.button("Get safety guidance"):
            q=question.lower()
            if any(k in q for k in ["fee","pay","money","deposit","registration"]):
                st.error("Do not pay money to obtain a job. Treat registration, interview, security deposit, equipment and mandatory training fees as serious warning signs. Verify through the employer's independently located official website.")
            elif any(k in q for k in ["otp","password","bank","upi","cvv"]):
                st.error("Never share OTPs, passwords, UPI PINs, CVV or banking credentials with a recruiter. Contact your bank immediately if you already shared them.")
            elif any(k in q for k in ["verify","company","genuine","real","fake"]):
                st.info("Find the company's official website independently, check its careers page, verify the email domain, and contact the organisation using contact details published on its official site. A low AI risk score is not proof of legitimacy.")
            elif any(k in q for k in ["report","fraud","scam","cheated"]):
                st.info("Preserve messages, payment receipts, phone numbers and URLs. In India, report cyber financial fraud promptly through the official National Cyber Crime Reporting Portal or helpline 1930. Use official government channels.")
            else:
                st.info("Share the job text or use Upload & File Analysis. Check for upfront fees, unrealistic salary promises, pressure tactics, suspicious email domains and requests for sensitive credentials.")

    elif page == "Prediction History":
        st.markdown("### Your prediction history")
        history = get_history(user_email)
        if history:
            hdf = pd.DataFrame(history, columns=["Analysis ID","Job Advertisement","ML Prediction","Fake Probability","Risk Score","Risk Level","Analysis Date"])
            f1,f2 = st.columns([2,1])
            with f1:
                search = st.text_input("Search advertisement text")
            with f2:
                risk_filter = st.selectbox("Filter by risk", ["All","High Risk","Medium Risk","Low Risk"])
            filtered = hdf.copy()
            if search:
                filtered = filtered[filtered["Job Advertisement"].str.contains(search, case=False, na=False)]
            if risk_filter != "All":
                filtered = filtered[filtered["Risk Level"] == risk_filter]
            st.caption(f"Showing {len(filtered)} of {len(hdf)} saved records.")
            st.dataframe(filtered.drop(columns=["Job Advertisement"]), use_container_width=True, hide_index=True)
            for _, row in filtered.iterrows():
                with st.expander(f"Analysis #{row['Analysis ID']} · {row['Analysis Date']} · {row['Risk Level']}"):
                    st.write(row["Job Advertisement"])
                    st.write(f"**ML prediction:** {row['ML Prediction']}")
                    st.write(f"**Estimated fake-job probability:** {row['Fake Probability']}%")
                    st.write(f"**Rule-based score:** {row['Risk Score']}/100")
        else:
            st.info("No prediction history yet. Analyse a job advertisement to create your first record.")

    elif page == "Compare Jobs":
        st.markdown("### Compare two job advertisements")
        st.caption("Compare model screening and configured warning indicators side by side. This is not an employer verification service.")
        ca,cb = st.columns(2)
        with ca:
            job_a = st.text_area("Job advertisement A", height=180, key="compare_a")
        with cb:
            job_b = st.text_area("Job advertisement B", height=180, key="compare_b")
        if st.button("Compare advertisements", use_container_width=True):
            if len(job_a.strip()) < 30 or len(job_b.strip()) < 30:
                st.warning("Please enter at least 30 characters for both advertisements.")
            else:
                try:
                    pa, qa = predict_job(job_a)
                    sa, ra, resa = detect_scam(job_a)
                    pb, qb = predict_job(job_b)
                    sb, rb, resb = detect_scam(job_b)
                    x,y = st.columns(2)
                    with x:
                        st.markdown("#### Advertisement A")
                        st.metric("ML result", pa)
                        st.metric("Fake probability", f"{qa}%")
                        st.metric("Rule-based risk", ra, f"{sa}/100")
                        for reason in resa: st.warning(reason)
                    with y:
                        st.markdown("#### Advertisement B")
                        st.metric("ML result", pb)
                        st.metric("Fake probability", f"{qb}%")
                        st.metric("Rule-based risk", rb, f"{sb}/100")
                        for reason in resb: st.warning(reason)
                except Exception as exc:
                    st.error(f"Comparison failed: {exc}")

    elif page == "Safety Guide":
        st.markdown("### Job search safety guide")
        guides = [
            ("Do not pay to get hired","Treat registration fees, security deposits, paid training promises or equipment payments as serious warning signs."),
            ("Verify independently","Find the employer's official website yourself and use its published contact details. Do not rely only on links or phone numbers in the message."),
            ("Check the sender","Look closely at email spelling and domain names. Free email accounts are not automatic proof of fraud, but should be checked carefully."),
            ("Protect sensitive information","Do not share OTPs, passwords, bank credentials or identity documents before verifying the employer and the purpose."),
            ("Be cautious with pressure","Unrealistic salary promises, instant selection and urgent deadlines deserve extra scrutiny."),
            ("Remember the limits of AI","A low risk score does not prove a job is genuine. Review the actual employer and offer independently."),
        ]
        for title, body in guides:
            with st.expander(title, expanded=False):
                st.write(body)

st.markdown('<div class="footer-note">JobShield AI · AI-assisted screening for safer job searches · Always verify employers independently</div>', unsafe_allow_html=True)
