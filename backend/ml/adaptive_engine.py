import numpy as np
from bson import ObjectId
import random
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.question_generator import QuestionGenerator
from ml.transformer_question_generator import TransformerQuestionGenerator

class AdaptiveEngine:
    def __init__(self):
        self.difficulty_adjustment_matrix = {
            'correct': {
                'fast': 1.5,
                'normal': 1.0,
                'slow': 0.5
            },
            'incorrect': {
                'fast': -1.5,
                'normal': -1.0,
                'slow': -0.5
            }
        }
        self.question_generator = QuestionGenerator()
        self.transformer_generator = TransformerQuestionGenerator()
        print(f"Question Generators initialized")
    
    def calculate_next_difficulty(self, current_difficulty, is_correct, time_taken):
        """Calculate the next question's difficulty based on performance"""
        if time_taken < 20:
            time_category = 'fast'
        elif time_taken < 60:
            time_category = 'normal'
        else:
            time_category = 'slow'
        
        result_key = 'correct' if is_correct else 'incorrect'
        adjustment = self.difficulty_adjustment_matrix[result_key][time_category]
        
        new_difficulty = current_difficulty + adjustment
        
        return max(1, min(10, new_difficulty))
    
    def get_next_question(self, db, subject, target_difficulty, asked_questions, 
                         enable_multimodal=False, enable_cross_subject=False):
        """Get the next question based on adaptive algorithm"""
        print(f"Getting next question: Subject={subject}, Difficulty={target_difficulty}")
        
        asked_ids = [ObjectId(q) if isinstance(q, str) else q for q in asked_questions]
        
        # Occasionally generate advanced questions
        use_advanced = random.random() < 0.3  # 30% chance for advanced questions
        
        if use_advanced and enable_multimodal and target_difficulty >= 4:
            try:
                # Generate multimodal question
                question = self.transformer_generator.generate_multimodal_question(
                    subject, 'General', int(target_difficulty)
                )
                result = db.questions.insert_one(question)
                question['_id'] = result.inserted_id
                print(f"Generated multimodal question")
                return question
            except Exception as e:
                print(f"Failed to generate multimodal question: {e}")
        
        # Regular question selection logic
        min_diff = max(1, target_difficulty - 1)
        max_diff = min(10, target_difficulty + 1)
        
        query = {
            'subject': subject,
            'difficulty': {'$gte': min_diff, '$lte': max_diff},
            '_id': {'$nin': asked_ids},
            '$and': [
                {'$or': [
                    {'is_sample': False},
                    {'is_sample': {'$exists': False}}
                ]},
                {'text': {'$not': {'$regex': '^Sample', '$options': 'i'}}}
            ]
        }
        
        questions = list(db.questions.find(query))
        
        if questions:
            questions.sort(key=lambda q: abs(q['difficulty'] - target_difficulty))
            selected = questions[0]
            print(f"Selected question from database: {selected['text'][:50]}...")
            return selected
        
        # Generate new question if needed
        generated_question = self.question_generator.generate_question(
            subject, int(target_difficulty)
        )
        
        result = db.questions.insert_one(generated_question)
        generated_question['_id'] = result.inserted_id
        
        return generated_question