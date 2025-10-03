from flask import Blueprint, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from ml.performance_analyzer import PerformanceAnalyzer
from bson import ObjectId

bp = Blueprint('analytics', __name__)
analyzer = PerformanceAnalyzer()

@bp.route('/student/<student_id>', methods=['GET'])
@jwt_required()
def get_student_analytics(student_id):
    mongo = current_app.mongo
    
    try:
        # Get all assessments for the student
        assessments = list(mongo.db.assessments.find({
            'student_id': ObjectId(student_id),
            'status': 'completed'
        }))
        
        if not assessments:
            # Return default analytics for new students
            return jsonify({
                'overall_accuracy': 0,
                'average_score': 0,
                'difficulty_progression': [],
                'topic_performance': {},
                'time_analysis': {
                    'average_time_per_question': 0,
                    'time_vs_accuracy': []
                },
                'improvement_trend': [],
                'strengths': [],
                'weaknesses': []
            }), 200
        
        # Get all responses
        responses = list(mongo.db.responses.find({
            'student_id': ObjectId(student_id)
        }))
        
        # Analyze performance
        analytics = analyzer.analyze_student_performance(assessments, responses, mongo.db)
        
        return jsonify(analytics), 200
        
    except Exception as e:
        print(f"Error in get_student_analytics: {str(e)}")
        return jsonify({'error': 'Failed to fetch analytics'}), 500

@bp.route('/teacher/overview', methods=['GET'])
@jwt_required()
def get_teacher_overview():
    mongo = current_app.mongo
    user_id = get_jwt_identity()
    
    try:
        # Verify teacher role
        user = mongo.db.users.find_one({'_id': ObjectId(user_id)})
        if user['role'] != 'teacher':
            return jsonify({'error': 'Unauthorized'}), 403
        
        # Get all students
        students = list(mongo.db.users.find({'role': 'student'}))
        
        analytics = []
        for student in students:
            student_assessments = list(mongo.db.assessments.find({
                'student_id': student['_id'],
                'status': 'completed'
            }))
            
            if student_assessments:
                student_analytics = {
                    'student_id': str(student['_id']),
                    'student_name': student['name'],
                    'total_assessments': len(student_assessments),
                    'average_score': sum(a['score'] for a in student_assessments) / len(student_assessments),
                    'subjects': list(set(a['subject'] for a in student_assessments))
                }
                analytics.append(student_analytics)
        
        return jsonify(analytics), 200
        
    except Exception as e:
        print(f"Error in get_teacher_overview: {str(e)}")
        return jsonify({'error': 'Failed to fetch overview'}), 500

@bp.route('/learning-gaps/<student_id>', methods=['GET'])
@jwt_required()
def get_learning_gaps(student_id):
    mongo = current_app.mongo
    
    try:
        # Get all incorrect responses
        incorrect_responses = list(mongo.db.responses.find({
            'student_id': ObjectId(student_id),
            'is_correct': False
        }))
        
        # Analyze gaps
        gaps = analyzer.identify_learning_gaps(incorrect_responses, mongo.db)
        
        return jsonify(gaps), 200
        
    except Exception as e:
        print(f"Error in get_learning_gaps: {str(e)}")
        return jsonify([]), 200  # Return empty array on error