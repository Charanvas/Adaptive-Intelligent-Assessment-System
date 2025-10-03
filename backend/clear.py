from pymongo import MongoClient
from config import Config

def clear_sample_questions():
    client = MongoClient(Config.MONGO_URI)
    db = client.adaptive_assessment
    
    # Remove all sample questions
    result = db.questions.delete_many({
        '$or': [
            {'text': {'$regex': 'sample.*question', '$options': 'i'}},
            {'text': {'$regex': 'question.*Difficulty.*-', '$options': 'i'}},
            {'is_sample': True}
        ]
    })
    
    print(f"Deleted {result.deleted_count} sample questions")
    
    # Show remaining questions count
    remaining = db.questions.count_documents({})
    print(f"Remaining questions: {remaining}")

if __name__ == "__main__":
    clear_sample_questions()