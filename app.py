import streamlit as st
import datetime
from utils import get_combined_text, generate_exam_content, build_exam_docx

# --- 🔐 HARDCODED API KEY ---
# PASTE YOUR KEY INSIDE THE QUOTES BELOW
# TEACHER_API_KEY = "AIzaSyAimss35IPSiMSALVWU530jPgDkWOtDq6g"
try:
    TEACHER_API_KEY = st.secrets["GOOGLE_API_KEY"]
except FileNotFoundError:
    st.error(
        "Secrets file not found! Please set up your API Key in .streamlit/secrets.toml"
    )
    st.stop()

# --- RATE LIMITER ---
if "usage_log" not in st.session_state:
    st.session_state.usage_log = {}


def check_rate_limit(user_id):
    now = datetime.datetime.now()
    if user_id in st.session_state.usage_log:
        last_used = st.session_state.usage_log[user_id]
        if (now - last_used).total_seconds() < 86400:
            return False
    st.session_state.usage_log[user_id] = now
    return True


# --- UI SETUP ---
st.set_page_config(page_title="Exam Generator", page_icon="🎓")
st.title("🎓 Exam Architect Pro")

# --- SIDEBAR ---
with st.sidebar:
    st.header("🔑 Teacher Access")
    # Removed API Key Input. Added simple Email login.
    user_id = st.text_input("Teacher Email", placeholder="teacher@school.com")

    st.divider()
    st.header("⚙️ Settings")
    mode = st.radio("Source Material:", ["📚 Course Notes", "📄 Sample Papers"])
    school_name = st.text_input("School Name", "AI High School")
    subject = st.text_input("Subject", "Computer Science")
    duration = st.text_input("Duration", "1.5 Hours")
    total_marks = st.text_input("Total Marks", "75")

# --- MAIN PAGE ---
col1, col2 = st.columns(2)

with col1:
    st.subheader("1. Blueprint")
    c1, c2 = st.columns(2)
    with c1:
        num_mcqs = st.number_input("# MCQs", value=5)
        num_short = st.number_input("# Short Qs", value=3)
        num_long = st.number_input("# Long Qs", value=2)
    with c2:
        st.write(" ")
        st.write(" ")
        marks_short = st.number_input("Marks per Short", value=5)
        marks_long = st.number_input("Marks per Long", value=10)
    difficulty = st.select_slider("Difficulty", options=["Easy", "Medium", "Hard"])

with col2:
    st.subheader("2. Upload Source")
    if mode == "📚 Course Notes":
        st.info("Upload Notes (PDF, Word, Excel, Images)")
    else:
        st.warning("Upload Past Papers (PDF, Word, Images)")

    uploaded_files = st.file_uploader(
        "Upload files",
        type=["pdf", "docx", "xlsx", "png", "jpg", "jpeg"],
        accept_multiple_files=True,
    )

# --- GENERATION ---
if st.button("🚀 Generate Exam Paper", type="primary"):
    if not user_id:
        st.error("Please enter your Email to login.")
    elif not uploaded_files:
        st.error("Please upload at least one file.")
    elif not check_rate_limit(user_id):
        st.error(f"🚫 Limit Reached. Try again in 24 hours.")
    else:
        with st.spinner("👀 Reading files and generating questions..."):
            # 1. READ FILES (Using the hardcoded key)
            text = get_combined_text(uploaded_files, TEACHER_API_KEY)

            # 2. DEBUG
            with st.expander("🕵️ Debug: View Extracted Text"):
                st.text(text[:5000])

            if not text.strip():
                st.error("Could not extract any text! Try a clearer image or PDF.")
            else:
                config = {
                    "num_mcqs": num_mcqs,
                    "num_short": num_short,
                    "num_long": num_long,
                    "marks_short": marks_short,
                    "marks_long": marks_long,
                    "difficulty": difficulty,
                }

                backend_mode = "generate" if "Notes" in mode else "extract"

                # PASSING HARDCODED KEY HERE
                ai_data = generate_exam_content(
                    TEACHER_API_KEY, text, config, backend_mode
                )

                if "error" in ai_data:
                    st.error(f"AI Error: {ai_data['error']}")
                    if "raw_text" in ai_data:
                        with st.expander("See Raw AI Output"):
                            st.write(ai_data["raw_text"])
                else:
                    header = {
                        "school_name": school_name,
                        "subject": subject,
                        "duration": duration,
                        "marks": total_marks,
                    }
                    output_file = "Exam_Paper.docx"
                    build_exam_docx(header, ai_data, output_file)

                    st.success("✅ Exam Generated!")
                    with open(output_file, "rb") as f:
                        st.download_button(
                            "📥 Download .docx", f, f"{subject}_Exam.docx"
                        )
