from datetime import datetime
from bson import ObjectId

class Question:
    def __init__(self, text, options, correct_answer, difficulty, topic, subject):
        self.text = text
        self.options = options  # List of options
        self.correct_answer = correct_answer  # Index of correct option
        self.difficulty = difficulty  # 1-10 scale
        self.topic = topic
        self.subject = subject
        self.created_at = datetime.utcnow()
        self.performance_stats = {
            'attempts': 0,
            'correct': 0,
            'avg_time': 0
        }
        
        # New fields for advanced questions
        self.type = 'multiple_choice'  # Can be: multiple_choice, essay, multimodal
        self.visual = None  # For multimodal questions
        self.rubric = None  # For essay questions
        self.key_concepts = []  # For concept checking
        self.reference_answer = None  # For essay grading
    
    def to_dict(self):
        data = {
            'text': self.text,
            'options': self.options,
            'correct_answer': self.correct_answer,
            'difficulty': self.difficulty,
            'topic': self.topic,
            'subject': self.subject,
            'created_at': self.created_at,
            'performance_stats': self.performance_stats,
            'type': self.type
        }
        
        # Include optional fields if present
        if self.visual:
            data['visual'] = self.visual
        if self.rubric:
            data['rubric'] = self.rubric
        if self.key_concepts:
            data['key_concepts'] = self.key_concepts
        if self.reference_answer:
            data['reference_answer'] = self.reference_answer
            
        return data