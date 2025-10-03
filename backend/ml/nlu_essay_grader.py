import re
import nltk
import spacy
from typing import Dict, List, Tuple, Optional
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import textstat
from transformers import pipeline
import torch

# Download required NLTK data
try:
    nltk.download('punkt', quiet=True)
    nltk.download('stopwords', quiet=True)
    nltk.download('wordnet', quiet=True)
except:
    pass

class NLUEssayGrader:
    def __init__(self):
        """Initialize NLU models for essay grading"""
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        
        # Load models
        self._load_models()
        
        # Grading rubric components
        self.rubric_weights = {
            'content_relevance': 0.35,
            'conceptual_understanding': 0.30,
            'writing_quality': 0.20,
            'creativity': 0.15
        }
        
    def _load_models(self):
        """Load required NLP models"""
        try:
            # Sentence embedding model for semantic similarity
            self.sentence_model = SentenceTransformer('all-MiniLM-L6-v2')
            
            # Spacy for linguistic analysis
            self.nlp = spacy.load('en_core_web_sm')
            
            # Sentiment/quality analysis
            self.quality_analyzer = pipeline(
                "text-classification",
                model="distilbert-base-uncased-finetuned-sst-2-english",
                device=0 if torch.cuda.is_available() else -1
            )
            
            print("NLU models loaded successfully")
        except Exception as e:
            print(f"Error loading NLU models: {e}")
            # Fallback to simpler models
            self.sentence_model = None
            self.nlp = None
            self.quality_analyzer = None
    
    def grade_essay_response(
        self, 
        question: str,
        student_answer: str,
        reference_answer: Optional[str] = None,
        key_concepts: Optional[List[str]] = None,
        max_score: int = 100
    ) -> Dict:
        """
        Grade an essay response using NLU
        
        Args:
            question: The essay question
            student_answer: Student's response
            reference_answer: Optional reference answer
            key_concepts: List of key concepts that should be mentioned
            max_score: Maximum possible score
            
        Returns:
            Detailed grading report with score and feedback
        """
        
        # Clean and preprocess text
        student_answer = self._preprocess_text(student_answer)
        
        # Initialize grading report
        report = {
            'total_score': 0,
            'max_score': max_score,
            'components': {},
            'feedback': [],
            'strengths': [],
            'improvements': []
        }
        
        # 1. Content Relevance Analysis
        relevance_score = self._assess_content_relevance(question, student_answer, reference_answer)
        report['components']['content_relevance'] = relevance_score
        
        # 2. Conceptual Understanding
        concept_score = self._assess_conceptual_understanding(student_answer, key_concepts)
        report['components']['conceptual_understanding'] = concept_score
        
        # 3. Writing Quality
        quality_score = self._assess_writing_quality(student_answer)
        report['components']['writing_quality'] = quality_score
        
        # 4. Creativity and Critical Thinking
        creativity_score = self._assess_creativity(student_answer, question)
        report['components']['creativity'] = creativity_score
        
        # Calculate total score
        weighted_score = sum(
            score['percentage'] * self.rubric_weights[component]
            for component, score in report['components'].items()
        )
        
        report['total_score'] = round(weighted_score * max_score / 100, 1)
        report['percentage'] = round(weighted_score, 1)
        
        # Generate feedback
        report['feedback'] = self._generate_feedback(report['components'], student_answer)
        report['strengths'] = self._identify_strengths(report['components'])
        report['improvements'] = self._suggest_improvements(report['components'])
        
        # Detect potential issues
        report['warnings'] = self._detect_issues(student_answer)
        
        return report
    
    def _preprocess_text(self, text: str) -> str:
        """Clean and normalize text"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text.strip())
        # Fix common encoding issues
        text = text.encode('ascii', 'ignore').decode('ascii')
        return text
    
    def _assess_content_relevance(
        self, 
        question: str, 
        answer: str, 
        reference: Optional[str] = None
    ) -> Dict:
        """Assess how relevant the answer is to the question"""
        
        score_data = {
            'percentage': 0,
            'details': {}
        }
        
        if not self.sentence_model:
            # Fallback to keyword matching
            return self._simple_relevance_check(question, answer)
        
        # Generate embeddings
        question_emb = self.sentence_model.encode([question])
        answer_emb = self.sentence_model.encode([answer])
        
        # Calculate semantic similarity
        similarity = cosine_similarity(question_emb, answer_emb)[0][0]
        score_data['details']['question_similarity'] = float(similarity)
        
        # If reference answer provided, compare with it
        if reference:
            ref_emb = self.sentence_model.encode([reference])
            ref_similarity = cosine_similarity(answer_emb, ref_emb)[0][0]
            score_data['details']['reference_similarity'] = float(ref_similarity)
            
            # Weighted average
            similarity = 0.6 * similarity + 0.4 * ref_similarity
        
        # Convert to percentage (with adjustment for typical ranges)
        score_data['percentage'] = min(100, max(0, similarity * 150))
        
        # Check if answer is too short
        if len(answer.split()) < 20:
            score_data['percentage'] *= 0.7
            score_data['details']['length_penalty'] = True
        
        return score_data
    
    def _assess_conceptual_understanding(
        self, 
        answer: str, 
        key_concepts: Optional[List[str]] = None
    ) -> Dict:
        """Assess understanding of key concepts"""
        
        score_data = {
            'percentage': 100,  # Start at 100 and deduct
            'details': {
                'concepts_found': [],
                'concepts_missing': []
            }
        }
        
        if not key_concepts:
            # Try to extract concepts from answer
            if self.nlp:
                doc = self.nlp(answer.lower())
                # Look for technical terms (proper nouns, specific patterns)
                concepts_mentioned = [
                    token.text for token in doc 
                    if token.pos_ in ['PROPN', 'NOUN'] and len(token.text) > 3
                ]
                score_data['details']['concepts_found'] = list(set(concepts_mentioned))[:10]
            return score_data
        
        # Check for key concepts
        answer_lower = answer.lower()
        for concept in key_concepts:
            concept_lower = concept.lower()
            # Check for exact match or variations
            if concept_lower in answer_lower or any(
                variant in answer_lower 
                for variant in self._generate_concept_variants(concept_lower)
            ):
                score_data['details']['concepts_found'].append(concept)
            else:
                score_data['details']['concepts_missing'].append(concept)
                score_data['percentage'] -= (100 / len(key_concepts))
        
        score_data['percentage'] = max(0, score_data['percentage'])
        return score_data
    
    def _generate_concept_variants(self, concept: str) -> List[str]:
        """Generate variations of a concept (plurals, common abbreviations, etc.)"""
        variants = [concept]
        
        # Plural/singular
        if concept.endswith('s'):
            variants.append(concept[:-1])
        else:
            variants.append(concept + 's')
        
        # Common variations
        if 'dna' in concept:
            variants.extend(['deoxyribonucleic acid', 'genetic material'])
        elif 'atp' in concept:
            variants.extend(['adenosine triphosphate', 'energy currency'])
        
        return variants
    
    def _assess_writing_quality(self, answer: str) -> Dict:
        """Assess grammar, structure, and clarity"""
        
        score_data = {
            'percentage': 100,
            'details': {
                'readability': 0,
                'sentence_count': 0,
                'avg_sentence_length': 0,
                'grammar_issues': []
            }
        }
        
        # Readability metrics
        try:
            flesch_score = textstat.flesch_reading_ease(answer)
            score_data['details']['readability'] = flesch_score
            
            # Good academic writing: 30-50 Flesch score
            if 30 <= flesch_score <= 50:
                readability_score = 100
            elif 20 <= flesch_score <= 60:
                readability_score = 80
            else:
                readability_score = 60
        except:
            readability_score = 70
        
        # Sentence structure analysis
        sentences = nltk.sent_tokenize(answer)
        score_data['details']['sentence_count'] = len(sentences)
        
        if len(sentences) < 3:
            score_data['percentage'] *= 0.7
            score_data['details']['grammar_issues'].append("Too few sentences")
        
        # Check sentence length variation
        if sentences:
            sentence_lengths = [len(s.split()) for s in sentences]
            score_data['details']['avg_sentence_length'] = np.mean(sentence_lengths)
            
            # Good variation in sentence length
            if np.std(sentence_lengths) < 3:
                score_data['percentage'] *= 0.9
                score_data['details']['grammar_issues'].append("Sentences lack variety")
        
        # Basic grammar checks
        if self.nlp:
            doc = self.nlp(answer)
            
            # Check for sentence fragments
            for sent in doc.sents:
                has_subject = any(token.dep_ in ['nsubj', 'nsubjpass'] for token in sent)
                has_verb = any(token.pos_ == 'VERB' for token in sent)
                
                if not (has_subject and has_verb) and len(sent) > 3:
                    score_data['details']['grammar_issues'].append("Possible sentence fragment detected")
                    score_data['percentage'] *= 0.95
        
        # Combine scores
        score_data['percentage'] = (score_data['percentage'] + readability_score) / 2
        return score_data
    
    def _assess_creativity(self, answer: str, question: str) -> Dict:
        """Assess original thinking and critical analysis"""
        
        score_data = {
            'percentage': 70,  # Base score
            'details': {
                'unique_insights': [],
                'critical_thinking_indicators': []
            }
        }
        
        # Look for critical thinking indicators
        critical_phrases = [
            'however', 'although', 'on the other hand', 'alternatively',
            'it could be argued', 'evidence suggests', 'this implies',
            'therefore', 'consequently', 'in contrast', 'for example',
            'specifically', 'moreover', 'furthermore'
        ]
        
        answer_lower = answer.lower()
        found_phrases = [phrase for phrase in critical_phrases if phrase in answer_lower]
        score_data['details']['critical_thinking_indicators'] = found_phrases
        
        # Boost score for critical thinking
        score_data['percentage'] += len(found_phrases) * 5
        
        # Check for examples or applications
        if any(indicator in answer_lower for indicator in ['for example', 'such as', 'like', 'instance']):
            score_data['percentage'] += 10
            score_data['details']['unique_insights'].append("Provides examples")
        
        # Check for personal insights or connections
        if any(phrase in answer_lower for phrase in ['i believe', 'in my opinion', 'i think', 'this shows']):
            score_data['percentage'] += 5
            score_data['details']['unique_insights'].append("Shows personal engagement")
        
        score_data['percentage'] = min(100, score_data['percentage'])
        return score_data
    
    def _generate_feedback(self, components: Dict, answer: str) -> List[str]:
        """Generate specific feedback based on analysis"""
        
        feedback = []
        
        # Content relevance feedback
        if components['content_relevance']['percentage'] < 60:
            feedback.append("Your answer needs to address the question more directly.")
        elif components['content_relevance']['percentage'] > 85:
            feedback.append("Excellent job staying focused on the question!")
        
        # Conceptual understanding feedback
        concepts = components['conceptual_understanding']['details']
        if concepts['concepts_missing']:
            feedback.append(f"Consider discussing these key concepts: {', '.join(concepts['concepts_missing'][:3])}")
        
        # Writing quality feedback
        writing = components['writing_quality']['details']
        if writing['avg_sentence_length'] > 25:
            feedback.append("Try breaking down some of your longer sentences for clarity.")
        
        if writing['grammar_issues']:
            feedback.append(f"Writing issues to address: {'; '.join(writing['grammar_issues'][:2])}")
        
        # Creativity feedback
        if components['creativity']['percentage'] < 50:
            feedback.append("Try to include more examples or critical analysis in your response.")
        
        return feedback
    
    def _identify_strengths(self, components: Dict) -> List[str]:
        """Identify what the student did well"""
        
        strengths = []
        
        for component, data in components.items():
            if data['percentage'] >= 80:
                if component == 'content_relevance':
                    strengths.append("Strong focus on answering the question")
                elif component == 'conceptual_understanding':
                    strengths.append("Good grasp of key concepts")
                elif component == 'writing_quality':
                    strengths.append("Clear and well-structured writing")
                elif component == 'creativity':
                    strengths.append("Excellent critical thinking and analysis")
        
        return strengths
    
    def _suggest_improvements(self, components: Dict) -> List[str]:
        """Suggest specific improvements"""
        
        improvements = []
        
        for component, data in components.items():
            if data['percentage'] < 60:
                if component == 'content_relevance':
                    improvements.append("Read the question carefully and ensure your answer directly addresses it")
                elif component == 'conceptual_understanding':
                    improvements.append("Review the key concepts and terminology for this topic")
                elif component == 'writing_quality':
                    improvements.append("Focus on writing clear, complete sentences with varied structure")
                elif component == 'creativity':
                    improvements.append("Include examples and explain your reasoning to show deeper understanding")
        
        return improvements
    
    def _detect_issues(self, answer: str) -> List[str]:
        """Detect potential issues like plagiarism indicators or memorization"""
        
        warnings = []
        
        # Check for memorization indicators
        memorization_phrases = [
            "as stated in the textbook",
            "according to page",
            "the definition is",
            "word for word"
        ]
        
        answer_lower = answer.lower()
        if any(phrase in answer_lower for phrase in memorization_phrases):
            warnings.append("Possible memorization detected - try to explain in your own words")
        
        # Check for extremely uniform sentence structure (copy-paste indicator)
        sentences = nltk.sent_tokenize(answer)
        if len(sentences) > 3:
            sentence_lengths = [len(s.split()) for s in sentences]
            if np.std(sentence_lengths) < 1:
                warnings.append("Sentence structure is very uniform - may indicate copied content")
        
        # Check for unusually formal language (potential plagiarism)
        formal_indicators = len([
            word for word in answer.split() 
            if len(word) > 12 and word.isalpha()
        ])
        
        if formal_indicators > len(answer.split()) * 0.1:
            warnings.append("Language may be too formal - ensure this is your own work")
        
        return warnings
    
    def compare_with_memorization(self, answer: str, reference_text: str) -> Dict:
        """Check if answer is memorized vs understood"""
        
        if not self.sentence_model:
            return {'is_memorized': False, 'confidence': 0}
        
        # Split into sentences
        answer_sentences = nltk.sent_tokenize(answer)
        reference_sentences = nltk.sent_tokenize(reference_text)
        
        # Check for exact matches
        exact_matches = sum(
            1 for sent in answer_sentences 
            if any(sent.strip() == ref.strip() for ref in reference_sentences)
        )
        
        # Check for high similarity
        if answer_sentences and reference_sentences:
            answer_emb = self.sentence_model.encode(answer_sentences)
            ref_emb = self.sentence_model.encode(reference_sentences)
            
            similarities = cosine_similarity(answer_emb, ref_emb)
            high_similarity_count = np.sum(similarities > 0.9)
            
            memorization_score = (exact_matches * 2 + high_similarity_count) / len(answer_sentences)
            
            return {
                'is_memorized': memorization_score > 0.7,
                'confidence': min(1.0, memorization_score),
                'exact_matches': exact_matches,
                'high_similarity_sentences': int(high_similarity_count)
            }
        
        return {'is_memorized': False, 'confidence': 0}