from flask import Flask
from flask_cors import CORS
from flask_pymongo import PyMongo
from flask_jwt_extended import JWTManager
from config import Config
from routes import auth, assessment, analytics, question, advanced_assessment

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)

# Initialize extensions
CORS(app, origins=['http://localhost:3000'], supports_credentials=True)
mongo = PyMongo(app)
jwt = JWTManager(app)

# Register blueprints
app.register_blueprint(auth.bp, url_prefix='/api/auth')
app.register_blueprint(assessment.bp, url_prefix='/api/assessment')
app.register_blueprint(analytics.bp, url_prefix='/api/analytics')
app.register_blueprint(question.bp, url_prefix='/api/questions')
app.register_blueprint(advanced_assessment.bp, url_prefix='/api/advanced')  # New route

# Make mongo available to other modules
app.mongo = mongo

@app.route('/')
def index():
    return {'message': 'Adaptive Assessment System API'}

@app.route('/api/test')
def test():
    return {'status': 'API is working'}

if __name__ == '__main__':
    app.run(debug=True, port=5000)