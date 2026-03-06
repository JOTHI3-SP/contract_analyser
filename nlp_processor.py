# nlp_processor.py
import streamlit as st
import re
import numpy as np
from sentence_transformers import SentenceTransformer
import faiss

class NlpProcessor:
    def __init__(self):
        try:
            # Only use sentence transformers for now - more reliable
            self.embedder = SentenceTransformer('all-MiniLM-L6-v2')
            self.text_chunks = None
            self.faiss_index = None
            
            # Simple rule-based analysis instead of heavy models
            self.risk_keywords = {
                'termination': ['terminate', 'termination', 'end', 'cancel', 'cancellation', 'breach'],
                'liability': ['liable', 'liability', 'damages', 'loss', 'penalty', 'fine'],
                'payment': ['payment', 'pay', 'fee', 'cost', 'price', 'invoice', 'billing'],
                'confidentiality': ['confidential', 'non-disclosure', 'secret', 'proprietary'],
                'non-compete': ['non-compete', 'competition', 'competitor', 'exclusive']
            }
            
        except Exception as e:
            st.error(f"Error initializing NLP models: {str(e)}")
            raise e

    def summarize(self, text):
        try:
            if not text or len(text.strip()) < 50:
                return "Document too short to summarize effectively."
            
            # Simple extractive summarization - take first and key sentences
            sentences = re.split(r'[.!?]+', text)
            sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
            
            # Take first few sentences and sentences with key terms
            summary_sentences = []
            key_terms = ['agreement', 'contract', 'party', 'shall', 'terms', 'conditions']
            
            # Add first 2 sentences
            summary_sentences.extend(sentences[:2])
            
            # Add sentences with key terms
            for sentence in sentences[2:10]:  # Check next 8 sentences
                if any(term in sentence.lower() for term in key_terms):
                    summary_sentences.append(sentence)
                    if len(summary_sentences) >= 5:
                        break
            
            return '. '.join(summary_sentences[:5]) + '.'
            
        except Exception as e:
            st.error(f"Error during summarization: {str(e)}")
            return f"Summarization failed: {str(e)}"

    def identify_risks(self, text):
        try:
            sentences = re.split(r'[.!?]+', text)
            risky_clauses = []

            for sentence in sentences[:50]:  # Limit to first 50 sentences
                sentence = sentence.strip()
                if len(sentence) > 20 and len(sentence) < 500:
                    
                    # Check for risk keywords
                    for risk_type, keywords in self.risk_keywords.items():
                        matches = sum(1 for keyword in keywords if keyword in sentence.lower())
                        if matches > 0:
                            confidence = min(0.9, 0.3 + (matches * 0.2))  # Simple confidence score
                            risky_clauses.append({
                                "clause": sentence,
                                "risk_type": risk_type,
                                "confidence": round(confidence, 2)
                            })
                            break  # Only assign one risk type per sentence
                        
            return risky_clauses[:10]  # Return top 10 risks
            
        except Exception as e:
            st.error(f"Error during risk analysis: {str(e)}")
            return []

    def extract_obligations(self, text):
        try:
            # Simple pattern matching for entities
            obligations = []
            
            # Look for dates
            date_patterns = [
                r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b',
                r'\b\d{1,2}\s+(January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{2,4}\b',
                r'\bwithin\s+\d+\s+days?\b',
                r'\b\d+\s+days?\s+after\b'
            ]
            
            for pattern in date_patterns:
                matches = re.finditer(pattern, text, re.IGNORECASE)
                for match in matches:
                    obligations.append({
                        "entity": match.group(),
                        "type": "Potential Deadline/Date"
                    })
            
            # Look for company names (simple pattern)
            company_patterns = [
                r'\b[A-Z][a-z]+\s+(?:Inc|LLC|Corp|Corporation|Company|Ltd)\b',
                r'\b[A-Z]{2,}\s+(?:Inc|LLC|Corp|Corporation|Company|Ltd)\b'
            ]
            
            for pattern in company_patterns:
                matches = re.finditer(pattern, text)
                for match in matches:
                    obligations.append({
                        "entity": match.group(),
                        "type": "Party/Organization"
                    })
            
            # Remove duplicates and limit results
            seen = set()
            unique_obligations = []
            for item in obligations:
                if item['entity'] not in seen:
                    seen.add(item['entity'])
                    unique_obligations.append(item)
                    if len(unique_obligations) >= 15:
                        break
                        
            return unique_obligations
            
        except Exception as e:
            st.error(f"Error during obligation extraction: {str(e)}")
            return []

    def setup_qa(self, text):
        try:
            # Chunk text for RAG - better chunking strategy
            sentences = re.split(r'[.!?]+', text)
            self.text_chunks = []
            
            current_chunk = ""
            for sentence in sentences:
                sentence = sentence.strip()
                if len(sentence) > 10:
                    if len(current_chunk + sentence) < 300:
                        current_chunk += sentence + ". "
                    else:
                        if current_chunk:
                            self.text_chunks.append(current_chunk.strip())
                        current_chunk = sentence + ". "
            
            if current_chunk:
                self.text_chunks.append(current_chunk.strip())
            
            # Limit chunks for performance
            self.text_chunks = self.text_chunks[:100]
            
            if not self.text_chunks:
                return
            
            # Create embeddings
            embeddings = self.embedder.encode(self.text_chunks, convert_to_tensor=True)
            
            # Create FAISS index
            self.faiss_index = faiss.IndexFlatL2(embeddings.shape[1])
            self.faiss_index.add(embeddings.cpu().detach().numpy())
            
        except Exception as e:
            st.error(f"Error setting up Q&A system: {str(e)}")
            self.text_chunks = None
            self.faiss_index = None

    def answer_question(self, question):
        try:
            if not self.faiss_index or not self.text_chunks:
                return "Please upload and process a document first."

            # Find relevant chunks
            question_embedding = self.embedder.encode([question], convert_to_tensor=True)
            _, I = self.faiss_index.search(question_embedding.cpu().detach().numpy(), k=3)
            
            # Build context from relevant chunks
            relevant_chunks = []
            for i in I[0]:
                if i < len(self.text_chunks):
                    relevant_chunks.append(self.text_chunks[i])
            
            if not relevant_chunks:
                return "Could not find relevant information to answer your question."
            
            context = " ".join(relevant_chunks)
            
            # Simple keyword-based answering
            question_lower = question.lower()
            context_lower = context.lower()
            
            # Look for direct matches or related content
            if any(word in context_lower for word in question_lower.split()):
                # Return the most relevant chunk
                return f"Based on the document: {relevant_chunks[0][:200]}..."
            else:
                return "I couldn't find specific information about that in the document. Try asking about terms, parties, dates, or obligations mentioned in the contract."
            
        except Exception as e:
            st.error(f"Error answering question: {str(e)}")
            return f"Error processing question: {str(e)}"