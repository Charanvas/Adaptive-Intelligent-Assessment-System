from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from models.question import Question
from bson import ObjectId

bp = Blueprint('questions', __name__)

@bp.route('/add', methods=['POST'])
@jwt_required()
def add_question():
    mongo = current_app.mongo
    user_id = get_jwt_identity()
    
    # Verify teacher role
    user = mongo.db.users.find_one({'_id': ObjectId(user_id)})
    if user['role'] != 'teacher':
        return jsonify({'error': 'Unauthorized'}), 403
    
    data = request.get_json()
    question = Question(
        text=data['text'],
        options=data['options'],
        correct_answer=data['correct_answer'],
        difficulty=data['difficulty'],
        topic=data['topic'],
        subject=data['subject']
    )
    
    result = mongo.db.questions.insert_one(question.to_dict())
    
    return jsonify({
        'id': str(result.inserted_id),
        'message': 'Question added successfully'
    }), 201

@bp.route('/list', methods=['GET'])
@jwt_required()
def list_questions():
    mongo = current_app.mongo
    
    subject = request.args.get('subject')
    query = {}
    if subject:
        query['subject'] = subject
    
    questions = list(mongo.db.questions.find(query))
    
    # Convert ObjectId to string
    for q in questions:
        q['_id'] = str(q['_id'])
    
    return jsonify(questions), 200