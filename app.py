# app.py
import streamlit as st
from utils import extract_text
from nlp_processor import NlpProcessor
import traceback

# Use caching to load the NLP model only once
@st.cache_resource
def load_nlp_processor():
    try:
        with st.spinner("Loading AI models... This may take a few minutes on first run."):
            return NlpProcessor()
    except Exception as e:
        st.error(f"Failed to load NLP models: {str(e)}")
        st.error("Please check your internet connection and try again.")
        return None

# --- Page Configuration ---
st.set_page_config(
    page_title="Contract Guardian AI",
    page_icon="🤖",
    layout="wide"
)

# --- App Title ---
st.title("📄 Contract Guardian AI")
st.write("Upload your contract (PDF or DOCX), and I'll analyze it for you.")

# --- File Uploader ---
uploaded_file = st.file_uploader("Choose a file", type=['pdf', 'docx'])

# --- Main Logic ---
if uploaded_file:
    # Load the NLP Processor
    processor = load_nlp_processor()
    
    if processor is None:
        st.error("Cannot proceed without NLP models. Please refresh and try again.")
        st.stop()
    
    try:
        with st.spinner("Analyzing your document... This might take a moment."):
            # Extract text from the uploaded file
            doc_text = extract_text(uploaded_file)
            
            if "Error" in doc_text or len(doc_text.strip()) < 50:
                st.error("Could not extract meaningful text from the document.")
                st.write(doc_text)
                st.stop()
            
            # Setup the Q&A system (RAG)
            processor.setup_qa(doc_text)
            
            # Perform all analyses
            summary = processor.summarize(doc_text)
            risks = processor.identify_risks(doc_text)
            obligations = processor.extract_obligations(doc_text)
            
    except Exception as e:
        st.error(f"Error processing document: {str(e)}")
        st.error("Please try with a different document or check the file format.")
        st.stop()

    st.success("Analysis Complete!")

    # --- Display Results in a 3-Column Layout ---
    col1, col2, col3 = st.columns([2, 1.5, 1.5])

    # --- Column 1: Document Viewer ---
    with col1:
        st.subheader("Document Viewer")
        st.text_area("Full Contract Text", doc_text, height=600)

    # --- Column 2: AI Insights ---
    with col2:
        st.subheader("AI Insights")
        tab1, tab2, tab3 = st.tabs(["🚨 Risk Analysis", "📝 Summary", "✅ Action Items"])

        with tab1:
            st.write("Potential risk clauses identified in the document:")
            if risks:
                for risk in risks:
                    st.error(f"**{risk['risk_type'].title()}:** {risk['clause']} (Confidence: {risk['confidence']})")
            else:
                st.info("No significant risks were found.")
        
        with tab2:
            st.write("A concise summary of the contract:")
            st.success(summary)
            
        with tab3:
            st.write("Key entities and potential deadlines extracted:")
            if obligations:
                for item in obligations:
                    st.warning(f"**{item['type']}:** {item['entity']}")
            else:
                st.info("No specific obligations or deadlines were extracted.")

    # --- Column 3: Interactive Tools ---
    with col3:
        st.subheader("Interactive Tools")
        
        st.markdown("##### Ask a Question")
        question = st.text_input("Ask anything about your document:")
        
        if question:
            with st.spinner("Finding an answer..."):
                answer = processor.answer_question(question)
                st.info(f"**Answer:** {answer}")

else:
    st.info("Upload a document to get started.")