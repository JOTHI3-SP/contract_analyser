# utils.py
import PyPDF2
import docx
import io
import streamlit as st

def extract_text(uploaded_file):
    """Extracts text from an uploaded file (PDF or DOCX)."""
    try:
        if uploaded_file.name.endswith('.pdf'):
            # Handle PDF
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(uploaded_file.read()))
            text = ""
            for page in pdf_reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
            
            if not text.strip():
                return "Could not extract text from PDF. The file might be image-based or corrupted."
            return text
            
        elif uploaded_file.name.endswith('.docx'):
            # Handle DOCX
            doc = docx.Document(io.BytesIO(uploaded_file.read()))
            text = ""
            for para in doc.paragraphs:
                if para.text.strip():
                    text += para.text + "\n"
            
            if not text.strip():
                return "Could not extract text from DOCX. The file might be empty or corrupted."
            return text
        else:
            return "Unsupported file format. Please upload a PDF or DOCX file."
            
    except Exception as e:
        st.error(f"Error processing file: {str(e)}")
        return f"Error extracting text: {str(e)}"