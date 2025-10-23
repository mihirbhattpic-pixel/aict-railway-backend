"""
Text Extraction Module - Lightweight version
"""
import os

class TextExtractor:
    """Extract text from various file formats"""
    
    def extract(self, file_path, file_type):
        """Extract text based on file type"""
        
        if file_type in ['.txt', '.md']:
            return self._extract_text(file_path)
        elif file_type == '.pdf':
            return self._extract_pdf(file_path)
        elif file_type in ['.docx', '.doc']:
            return self._extract_docx(file_path)
        else:
            return self._extract_text(file_path)
    
    def _extract_text(self, file_path):
        """Extract from plain text files"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                text = f.read()
            
            return {
                'text': text,
                'word_count': len(text.split()),
                'char_count': len(text),
                'extraction_method': 'plain_text'
            }
        except:
            return {'text': '', 'word_count': 0, 'char_count': 0, 'extraction_method': 'failed'}
    
    def _extract_pdf(self, file_path):
        """Extract from PDF"""
        try:
            import PyMuPDF as fitz
            doc = fitz.open(file_path)
            text = ""
            for page in doc:
                text += page.get_text()
            doc.close()
            
            return {
                'text': text,
                'word_count': len(text.split()),
                'char_count': len(text),
                'extraction_method': 'PyMuPDF'
            }
        except:
            return self._extract_text(file_path)
    
    def _extract_docx(self, file_path):
        """Extract from DOCX"""
        try:
            from docx import Document
            doc = Document(file_path)
            text = "\n".join([para.text for para in doc.paragraphs])
            
            return {
                'text': text,
                'word_count': len(text.split()),
                'char_count': len(text),
                'extraction_method': 'python-docx'
            }
        except:
            return self._extract_text(file_path)
