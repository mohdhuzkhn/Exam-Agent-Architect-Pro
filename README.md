***

# 🎓 Exam Architect Pro
### AI-Powered Automated Examination System utilizing Google Gemini

**Exam Architect Pro** is an intelligent SaaS tool designed to save educators hours of manual work. It transforms unstructured course materials (PDFs, Images, Word Docs) into perfectly formatted, ready-to-print exam papers in seconds.

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://share.streamlit.io/)

---

## 🌟 Key Features

*   **🧠 Multimodal Knowledge Base:** Accepts **PDFs, Word Docs, Excel sheets, and Images**. Uses Computer Vision to extract math formulas and handwritten text.
*   **⚡ Dual-Engine Logic:**
    *   **Creative Mode:** Generates *brand new* questions based on course notes.
    *   **Extraction Mode:** intelligently extracts and shuffles questions from uploaded *sample papers*.
*   **🎨 Custom Blueprint:** Teachers define the exact structure: Number of MCQs, Short/Long questions, Marks distribution, and Difficulty level.
*   **📄 Native .DOCX Generation:** outputs a professionally formatted Microsoft Word document with headers, sections, and spacing, ready for printing.
*   **🛡️ Rate Limiting & Security:** Built-in session tracking to limit usage (e.g., 1 paper per day) and secure API key management.

---

## 🛠️ Technical Tech Stack

| Component | Technology | Role |
| :--- | :--- | :--- |
| **Frontend** | Streamlit | Interactive Web Interface & State Management |
| **AI Model** | **Google Gemini 1.5 Flash** | 1M+ Token Context Window & JSON Generation |
| **Vision** | Gemini Vision API | OCR for Images & Handwritten Math |
| **Doc Processing** | PyPDF, Python-Docx, Pandas | Text Extraction & Document Building |
| **Security** | Streamlit Secrets | Encrypted API Key Management |

---

## 🏗️ How it Works

1.  **Ingestion:** The user uploads files. The system auto-detects the format (PDF, Image, etc.) and routes it to the specific extractor.
2.  **Context Construction:** A massive context window (up to 1M tokens) aggregates the text.
3.  **Prompt Engineering:** The system dynamically builds a prompt based on the user's configuration (Difficulty, Marks, Question Types) and enforces strict JSON output.
4.  **Generation:** Google Gemini generates the questions, options, and answers.
5.  **Rendering:** The `build_exam_docx` engine takes the raw JSON and constructs a styled Word Document using `python-docx`.

---

## 🚀 Installation & Setup

Follow these steps to run the project locally.

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/exam-architect-pro.git
cd exam-architect-pro
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Secrets
Create a folder named `.streamlit` and a file inside it named `secrets.toml`:
```toml
# .streamlit/secrets.toml
GOOGLE_API_KEY = "YOUR_GEMINI_API_KEY_HERE"
```

### 4. Run the App
```bash
streamlit run app.py
```

---

## 📂 Project Structure

```text
Exam-Architect-Pro/
├── app.py              # Main frontend application & UI logic
├── utils.py            # Backend logic (AI interaction, File processing, Doc generation)
├── requirements.txt    # Python dependencies
├── .gitignore          # Prevents secrets from being uploaded
└── README.md           # Project Documentation
```

---

## 👨‍💻 Author

**Muhammad Huzaifa Khan**
*AI/ML Engineer*

---
