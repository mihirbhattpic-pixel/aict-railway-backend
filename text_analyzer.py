"""
Text Analytics Module
"""
import numpy as np

class TextAnalyzer:
    """Analyze text readability and style"""
    
    def __init__(self):
        try:
            import textstat
            self.textstat = textstat
            self.textstat_available = True
        except:
            self.textstat = None
            self.textstat_available = False
    
    def analyze(self, text):
        """Perform comprehensive text analysis"""
        
        if not text or len(text.strip()) < 100:
            return self._empty_result()
        
        sentences = [s.strip() for s in text.split('.') if s.strip()]
        words = text.split()
        
        return {
            'readability': self._calculate_readability(text),
            'sentence_statistics': {
                'sentence_count': len(sentences),
                'avg_sentence_length': round(len(words) / max(len(sentences), 1), 1),
                'sentence_length_variance': round(np.var([len(s.split()) for s in sentences]), 1)
            },
            'vocabulary_analysis': {
                'total_words': len(words),
                'unique_words': len(set(words)),
                'vocabulary_diversity_ttr': round(len(set(words)) / max(len(words), 1), 3),
                'academic_vocabulary_count': len([w for w in words if len(w) > 7])
            }
        }
    
    def _calculate_readability(self, text):
        """Calculate readability metrics"""
        
        if self.textstat_available:
            try:
                flesch_score = self.textstat.flesch_reading_ease(text)
                fk_grade = self.textstat.flesch_kincaid_grade(text)
                fog = self.textstat.gunning_fog(text)
                smog = self.textstat.smog_index(text)
                
                return {
                    'flesch_reading_ease': {
                        'score': round(flesch_score, 1),
                        'interpretation': self._interpret_flesch(flesch_score)
                    },
                    'flesch_kincaid_grade': round(fk_grade, 1),
                    'gunning_fog_index': round(fog, 1),
                    'smog_index': round(smog, 1)
                }
            except:
                pass
        
        # Fallback: estimate based on word/sentence count
        words = text.split()
        sentences = text.split('.')
        avg_words_per_sentence = len(words) / max(len(sentences), 1)
        
        # Rough Flesch estimate
        flesch_estimate = 206.835 - 1.015 * avg_words_per_sentence
        
        return {
            'flesch_reading_ease': {
                'score': round(flesch_estimate, 1),
                'interpretation': self._interpret_flesch(flesch_estimate)
            },
            'flesch_kincaid_grade': round(avg_words_per_sentence / 2.5, 1),
            'gunning_fog_index': round(avg_words_per_sentence / 2, 1),
            'smog_index': round(avg_words_per_sentence / 2.5, 1)
        }
    
    def _interpret_flesch(self, score):
        """Interpret Flesch score"""
        if score >= 60:
            return "Standard - 8th-9th grade"
        elif score >= 50:
            return "Fairly Difficult - 10th-12th grade"
        elif score >= 30:
            return "Difficult - College"
        else:
            return "Very Difficult - Graduate"
    
    def _empty_result(self):
        return {
            'readability': {},
            'sentence_statistics': {},
            'vocabulary_analysis': {}
        }
