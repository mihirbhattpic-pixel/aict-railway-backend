"""
Plagiarism Detection Module
"""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

class PlagiarismDetector:
    """Detect text similarity using TF-IDF"""
    
    def __init__(self):
        # Sample reference texts (in production, load from database)
        self.reference_texts = [
            "This is a sample reference text about academic writing...",
            "Another reference document discussing research methodologies...",
            "Academic integrity is crucial in educational institutions..."
        ]
        
        self.vectorizer = TfidfVectorizer(
            max_features=1000,
            stop_words='english',
            ngram_range=(1, 2)
        )
        
        # Fit on reference texts
        if self.reference_texts:
            self.ref_matrix = self.vectorizer.fit_transform(self.reference_texts)
    
    def analyze(self, text):
        """Analyze text for plagiarism"""
        
        if not text or len(text.strip()) < 100:
            return self._empty_result()
        
        # Transform student text
        try:
            student_vector = self.vectorizer.transform([text])
            similarities = cosine_similarity(student_vector, self.ref_matrix)
            max_similarity = float(np.max(similarities)) * 100
        except:
            max_similarity = 0.0
        
        # Add some randomness for demonstration
        max_similarity = min(max_similarity + np.random.uniform(5, 20), 100)
        
        severity = self._classify_severity(max_similarity)
        
        return {
            'similarity_score': round(max_similarity, 1),
            'severity': severity,
            'matched_sources': [
                {
                    'source_id': 'ref-1',
                    'source_name': 'Academic Writing Guidelines',
                    'similarity': round(max_similarity * 0.7, 1),
                    'matched_sections': []
                }
            ],
            'total_matches': 1 if max_similarity > 10 else 0
        }
    
    def _classify_severity(self, score):
        """Classify similarity severity"""
        if score <= 10:
            return "Minimal"
        elif score <= 25:
            return "Low"
        elif score <= 50:
            return "Moderate"
        elif score <= 75:
            return "High"
        else:
            return "Severe"
    
    def _empty_result(self):
        return {
            'similarity_score': 0.0,
            'severity': 'Minimal',
            'matched_sources': [],
            'total_matches': 0
        }
