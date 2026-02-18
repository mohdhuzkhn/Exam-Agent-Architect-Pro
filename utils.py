import google.generativeai as genai
import json
import pandas as pd
from pypdf import PdfReader
from docx import Document
from PIL import Image
import re

# --- EXTRACTORS ---


def extract_from_pdf(file):
    try:
        reader = PdfReader(file)
        text = ""
        for page in reader.pages:
            text += (page.extract_text() or "") + "\n"
        return text
    except:
        return ""


def extract_from_docx(file):
    try:
        doc = Document(file)
        return "\n".join([p.text for p in doc.paragraphs])
    except:
        return ""


def extract_from_excel(file):
    try:
        df = pd.read_excel(file)
        return df.to_string()
    except:
        return ""


def extract_from_image(file, api_key):
    try:
        genai.configure(api_key=api_key)
        img = Image.open(file)
        prompt = "Extract all text and math formulas from this image."

        # List of models to try in order of priority
        # Note: 'models/' prefix is often required depending on your library version
        models_to_try = ["gemini-3-flash", "gemini-2.5-flash"]

        last_error = None

        for model_name in models_to_try:
            try:
                model = genai.GenerativeModel(model_name)
                response = model.generate_content([prompt, img])
                return response.text  # Success! Return the text immediately.
            except Exception as e:
                last_error = e
                # If this model failed, the loop continues to the next model automatically
                continue

        # If the code reaches here, it means all models in the list failed
        return f"[Error: All models exhausted. Last error: {str(last_error)}]"

    except Exception as e:
        return f"[System Error: {str(e)}]"


# --- MASTER FUNCTIONS ---


def get_combined_text(uploaded_files, api_key):
    full_text = ""
    for file in uploaded_files:
        file_name = file.name.lower()
        content = ""
        if file_name.endswith(".pdf"):
            content = extract_from_pdf(file)
        elif file_name.endswith((".docx", ".doc")):
            content = extract_from_docx(file)
        elif file_name.endswith((".xlsx", ".xls")):
            content = extract_from_excel(file)
        elif file_name.endswith((".png", ".jpg", ".jpeg")):
            content = extract_from_image(file, api_key)
        full_text += f"\n--- FILE: {file.name} ---\n{content}\n"
    return full_text


def clean_json(text):
    text = text.strip()
    if text.startswith("```json"):
        text = text[7:]
    if text.startswith("```"):
        text = text[3:]
    if text.endswith("```"):
        text = text[:-3]
    return text.strip()


def generate_exam_content(api_key, context_text, config, mode="generate"):
    genai.configure(api_key=api_key)

    # --- MODEL SELECTION ---
    # Attempting to use the newer model as requested.
    # If "gemini-2.5-flash" gives an error, change this to "gemini-1.5-flash-001"
    # model_name = 'gemini-1.5-flash-001' # Recommended stable version
    # model_name = 'gemini-2.0-flash-exp' # Try this if you want the cutting edge
    model_name = "gemini-3-flash-preview"  # Try this if you want the cutting edge

    model = genai.GenerativeModel(model_name)

    if mode == "extract":
        task = "You are an Editor. Extract questions exactly as they appear."
    else:
        task = "You are a Teacher. Create NEW questions based on the notes."

    prompt = f"""
    {task}
    
    REQUIREMENTS:
    1. {config['num_mcqs']} MCQs.
    2. {config['num_short']} Short Qs ({config['marks_short']} Marks).
    3. {config['num_long']} Long Qs ({config['marks_long']} Marks).
    4. Difficulty: {config['difficulty']}.
    
    SOURCE MATERIAL:
    {context_text[:1000000]} 
    
    OUTPUT FORMAT (Strict JSON):
    {{
        "mcqs": [ {{ "q": "Question?", "options": ["A) opt1", "B) opt2"], "answer": "Option" }} ],
        "short_qs": [ {{ "q": "Question?", "marks": "{config['marks_short']}" }} ],
        "long_qs": [ {{ "q": "Question?", "marks": "{config['marks_long']}" }} ]
    }}
    """

    try:
        response = model.generate_content(
            prompt, generation_config={"response_mime_type": "application/json"}
        )
        return json.loads(clean_json(response.text))
    except Exception as e:
        return {
            "error": str(e),
            "raw_text": response.text if "response" in locals() else "No response",
        }


def build_exam_docx(header_info, ai_content, output_path):
    doc = Document()
    head = doc.add_heading(header_info["school_name"], 0)
    head.alignment = 1
    p = doc.add_paragraph(
        f"Subject: {header_info['subject']} | Duration: {header_info['duration']} | Marks: {header_info['marks']}"
    )
    p.alignment = 1
    doc.add_paragraph("_" * 70)

    sections = [
        ("mcqs", "Section A: MCQs"),
        ("short_qs", "Section B: Short Qs"),
        ("long_qs", "Section C: Long Qs"),
    ]

    for key, title in sections:
        if ai_content.get(key):
            doc.add_heading(title, level=1)
            for i, item in enumerate(ai_content[key], 1):
                doc.add_paragraph(f"Q{i}. {item['q']}").bold = True
                if key == "mcqs":
                    for opt in item.get("options", []):
                        doc.add_paragraph(f"   {opt}")
                else:
                    doc.add_paragraph(f"({item.get('marks')} Marks)\n\n\n")

    doc.save(output_path)
    return output_path
