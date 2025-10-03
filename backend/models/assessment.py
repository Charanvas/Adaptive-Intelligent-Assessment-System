from datetime import datetime
from bson import ObjectId

class Assessment:
    def __init__(self, student_id, subject, total_questions=10):
        self.student_id = ObjectId(student_id)
        self.subject = subject
        self.total_questions = total_questions
        self.questions = []  # List of question IDs
        self.responses = []  # List of response objects
        self.current_difficulty = 5  # Start at medium difficulty
        self.status = 'in_progress'  # in_progress, completed
        self.started_at = datetime.utcnow()
        self.completed_at = None
        self.score = 0
        self.adaptive_path = []  # Track difficulty changes
    
    def to_dict(self):
        return {
            'student_id': self.student_id,
            'subject': self.subject,
            'total_questions': self.total_questions,
            'questions': self.questions,
            'responses': self.responses,
            'current_difficulty': self.current_difficulty,
            'status': self.status,
            'started_at': self.started_at,
            'completed_at': self.completed_at,
            'score': self.score,
            'adaptive_path': self.adaptive_path
        }