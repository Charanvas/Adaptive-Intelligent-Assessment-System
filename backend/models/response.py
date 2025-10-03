from datetime import datetime
from bson import ObjectId

class Response:
    def __init__(self, assessment_id, question_id, student_id, answer, is_correct, time_taken):
        self.assessment_id = ObjectId(assessment_id)
        self.question_id = ObjectId(question_id)
        self.student_id = ObjectId(student_id)
        self.answer = answer
        self.is_correct = is_correct
        self.time_taken = time_taken  # in seconds
        self.created_at = datetime.utcnow()
    
    def to_dict(self):
        return {
            'assessment_id': self.assessment_id,
            'question_id': self.question_id,
            'student_id': self.student_id,
            'answer': self.answer,
            'is_correct': self.is_correct,
            'time_taken': self.time_taken,
            'created_at': self.created_at
        }