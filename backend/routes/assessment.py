from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from models.assessment import Assessment
from models.response import Response
from ml.adaptive_engine import AdaptiveEngine
from bson import ObjectId
import json

bp = Blueprint('assessment', __name__)
adaptive_engine = AdaptiveEngine()

@bp.route('/start', methods=['POST'])
@jwt_required()
def start_assessment():
    mongo = current_app.mongo
    student_id = get_jwt_identity()
    
    data = request.get_json()
    subject = data.get('subject', 'Mathematics')
    total_questions = data.get('total_questions', 10)
    
    # Create new assessment
    assessment = Assessment(student_id, subject, total_questions)
    result = mongo.db.assessments.insert_one(assessment.to_dict())
    
    # Get first question
    first_question = adaptive_engine.get_next_question(
        mongo.db, 
        subject, 
        assessment.current_difficulty,
        []
    )
    
    if first_question:
        # Update assessment with first question
        mongo.db.assessments.update_one(
            {'_id': result.inserted_id},
            {'$push': {'questions': first_question['_id']}}
        )
        
        # Convert ObjectId to string for JSON serialization
        question_data = {
            'id': str(first_question['_id']),
            'text': first_question['text'],
            'options': first_question['options'],
            'question_number': 1,
            'total_questions': total_questions,
            'difficulty': first_question['difficulty'],
            'topic': first_question.get('topic', 'General')
        }
        
        return jsonify({
            'assessment_id': str(result.inserted_id),
            'question': question_data
        }), 200
    
    return jsonify({'error': 'No questions available'}), 404

@bp.route('/submit-answer', methods=['POST'])
@jwt_required()
def submit_answer():
    mongo = current_app.mongo
    student_id = get_jwt_identity()
    
    data = request.get_json()
    assessment_id = data.get('assessment_id')
    question_id = data.get('question_id')
    answer = data.get('answer')
    time_taken = data.get('time_taken', 30)
    
    # Get assessment
    assessment = mongo.db.assessments.find_one({'_id': ObjectId(assessment_id)})
    if not assessment:
        return jsonify({'error': 'Assessment not found'}), 404
    
    # Get question to check answer
    question = mongo.db.questions.find_one({'_id': ObjectId(question_id)})
    is_correct = question['correct_answer'] == answer
    
    # Save response
    response = Response(assessment_id, question_id, student_id, answer, is_correct, time_taken)
    mongo.db.responses.insert_one(response.to_dict())
    
    # Update assessment
    assessment['responses'].append({
        'question_id': ObjectId(question_id),
        'answer': answer,
        'is_correct': is_correct,
        'time_taken': time_taken
    })
    
    # Update difficulty based on performance
    new_difficulty = adaptive_engine.calculate_next_difficulty(
        assessment['current_difficulty'],
        is_correct,
        time_taken
    )
    
    assessment['current_difficulty'] = new_difficulty
    assessment['adaptive_path'].append({
        'question_number': len(assessment['responses']),
        'difficulty': new_difficulty,
        'correct': is_correct
    })
    
    # Check if assessment is complete
    if len(assessment['responses']) >= assessment['total_questions']:
        assessment['status'] = 'completed'
        assessment['completed_at'] = Assessment(student_id, assessment['subject']).to_dict()['started_at']
        assessment['score'] = sum(1 for r in assessment['responses'] if r['is_correct'])
        
        mongo.db.assessments.update_one(
            {'_id': ObjectId(assessment_id)},
            {'$set': assessment}
        )
        
        return jsonify({
            'completed': True,
            'score': assessment['score'],
            'total': assessment['total_questions'],
            'explanation': question.get('explanation', '')
        }), 200
    
    # Get next question
    asked_questions = assessment['questions']
    next_question = adaptive_engine.get_next_question(
        mongo.db,
        assessment['subject'],
        new_difficulty,
        asked_questions
    )
    
    if next_question:
        assessment['questions'].append(next_question['_id'])
        
        mongo.db.assessments.update_one(
            {'_id': ObjectId(assessment_id)},
            {'$set': assessment}
        )
        
        question_data = {
            'id': str(next_question['_id']),
            'text': next_question['text'],
            'options': next_question['options'],
            'question_number': len(assessment['responses']) + 1,
            'total_questions': assessment['total_questions'],
            'difficulty': next_question['difficulty'],
            'topic': next_question.get('topic', 'General')
        }
        
        return jsonify({
            'completed': False,
            'question': question_data,
            'current_difficulty': new_difficulty,
            'last_answer_correct': is_correct,
            'explanation': question.get('explanation', '')
        }), 200
    
    return jsonify({'error': 'No more questions available'}), 404

@bp.route('/history', methods=['GET'])
@jwt_required()
def get_assessment_history():
    mongo = current_app.mongo
    student_id = get_jwt_identity()
    
    assessments = list(mongo.db.assessments.find(
        {'student_id': ObjectId(student_id)},
        {'responses': 0}  # Exclude detailed responses
    ))
    
    # Convert ObjectId to string
    for assessment in assessments:
        assessment['_id'] = str(assessment['_id'])
        assessment['student_id'] = str(assessment['student_id'])
        assessment['questions'] = [str(q) for q in assessment['questions']]
    
    return jsonify(assessments), 200

@bp.route('/live-stats', methods=['GET'])
@jwt_required()
def get_live_stats():
    mongo = current_app.mongo
    student_id = get_jwt_identity()
    
    # Get real-time statistics
    total_assessments = mongo.db.assessments.count_documents({'student_id': ObjectId(student_id)})
    completed = list(mongo.db.assessments.find({
        'student_id': ObjectId(student_id),
        'status': 'completed'
    }))
    
    if completed:
        avg_score = sum(a['score'] for a in completed) / len(completed)
        recent_score = completed[-1]['score'] if completed else 0
    else:
        avg_score = 0
        recent_score = 0
    
    return jsonify({
        'total_assessments': total_assessments,
        'completed_assessments': len(completed),
        'average_score': round(avg_score, 1),
        'recent_score': recent_score
    }), 200