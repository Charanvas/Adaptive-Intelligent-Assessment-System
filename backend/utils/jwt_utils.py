from functools import wraps
from flask import jsonify
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
from bson import ObjectId

def teacher_required():
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            verify_jwt_in_request()
            from flask import current_app
            mongo = current_app.mongo
            
            user_id = get_jwt_identity()
            user = mongo.db.users.find_one({'_id': ObjectId(user_id)})
            
            if not user or user['role'] != 'teacher':
                return jsonify({'error': 'Teacher access required'}), 403
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator