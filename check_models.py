import google.generativeai as genai
import os
from dotenv import load_dotenv

# Replace with your actual key directly if you don't use .env
api_key = "AIzaSyAimss35IPSiMSALVWU530jPgDkWOtDq6g" 
genai.configure(api_key=api_key)

print("Checking available models...")
try:
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(f"- {m.name}")
except Exception as e:
    print(f"Error: {e}")
    