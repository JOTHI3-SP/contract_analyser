# 🤖 Contract Guardian AI

An intelligent contract analysis tool that uses AI to summarize, analyze risks, extract obligations, and answer questions about your contracts.

## Features

- **Document Upload**: Supports PDF and DOCX files
- **AI Summarization**: Get concise summaries of long contracts
- **Risk Analysis**: Identify potential risk clauses automatically
- **Obligation Extraction**: Find key parties, dates, and deadlines
- **Interactive Q&A**: Ask questions about your contract

## Quick Start

### Option 1: Easy Run (Recommended)
```bash
python run.py
```

### Option 2: Manual Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Run the application
streamlit run app.py
```

## First Run Notes

- **Download Time**: First run will download AI models (~1-2GB)
- **Processing Time**: Initial model loading takes 2-5 minutes
- **Memory Usage**: Requires ~4GB RAM for optimal performance

## Usage

1. Open your browser to the displayed URL (usually http://localhost:8501)
2. Upload a PDF or DOCX contract file
3. Wait for AI analysis to complete
4. Review the results in three sections:
   - **Document Viewer**: Full contract text
   - **AI Insights**: Risk analysis, summary, and action items
   - **Interactive Tools**: Ask questions about the contract

## Supported File Types

- PDF files (.pdf)
- Microsoft Word documents (.docx)

## System Requirements

- Python 3.8+
- 4GB+ RAM recommended
- Internet connection (for initial model download)

## Troubleshooting

- **Slow performance**: Reduce document size or restart the application
- **Memory errors**: Close other applications or use a smaller document
- **Model loading fails**: Check internet connection and try again

## Technical Details

- Built with Streamlit for the web interface
- Uses Hugging Face Transformers for AI models
- FAISS for efficient document search
- Sentence Transformers for embeddings