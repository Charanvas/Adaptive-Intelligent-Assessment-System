from pymongo import MongoClient
from config import Config

def get_db():
    client = MongoClient(Config.MONGO_URI)
    return client.adaptive_assessment

def init_db():
    """Initialize database with indexes"""
    db = get_db()
    
    # Create indexes
    db.users.create_index('email', unique=True)
    db.questions.create_index([('subject', 1), ('difficulty', 1)])
    db.assessments.create_index('student_id')
    db.responses.create_index([('student_id', 1), ('assessment_id', 1)])
    
    return db