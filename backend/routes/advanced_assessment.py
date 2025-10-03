from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from ml.transformer_question_generator import TransformerQuestionGenerator
from ml.nlu_essay_grader import NLUEssayGrader
from services.question_generator import QuestionGenerator
from bson import ObjectId
from datetime import datetime
import base64

bp = Blueprint('advanced_assessment', __name__)

# Initialize components
transformer_gen = TransformerQuestionGenerator()
essay_grader = NLUEssayGrader()
question_gen = QuestionGenerator()

@bp.route('/generate-multimodal', methods=['POST'])
@jwt_required()
def generate_multimodal_question():
    """Generate a multimodal question with visuals"""
    try:
        data = request.get_json()
        subject = data.get('subject', 'Mathematics')
        topic = data.get('topic', 'General')
        difficulty = data.get('difficulty', 5)
        include_visual = data.get('include_visual', True)
        
        # Generate multimodal question
        question = transformer_gen.generate_multimodal_question(
            subject, topic, difficulty, include_visual
        )
        
        # Store in database
        mongo = current_app.mongo
        result = mongo.db.questions.insert_one(question)
        question['_id'] = str(result.inserted_id)
        
        # Convert visual data if present
        if 'visual' in question:
            question['visual']['id'] = str(result.inserted_id) + '_visual'
        
        return jsonify(question), 200
        
    except Exception as e:
        print(f"Error generating multimodal question: {e}")
        return jsonify({'error': str(e)}), 500

@bp.route('/generate-cross-subject', methods=['POST'])
@jwt_required()
def generate_cross_subject_question():
    """Generate questions that integrate multiple subjects"""
    try:
        data = request.get_json()
        subjects = data.get('subjects', ['Mathematics', 'Physics'])
        difficulty = data.get('difficulty', 5)
        
        # Generate cross-subject question
        question = transformer_gen.generate_cross_subject_question(subjects, difficulty)
        
        # Store in database
        mongo = current_app.mongo
        result = mongo.db.questions.insert_one(question)
        question['_id'] = str(result.inserted_id)
        
        return jsonify(question), 200
        
    except Exception as e:
        print(f"Error generating cross-subject question: {e}")
        return jsonify({'error': str(e)}), 500

@bp.route('/generate-current-events', methods=['POST'])
@jwt_required()
def generate_current_events_question():
    """Generate questions based on current events"""
    try:
        data = request.get_json()
        subject = data.get('subject', 'Science')
        difficulty = data.get('difficulty', 5)
        
        # Generate current events question
        question = transformer_gen.generate_current_events_question(subject, difficulty)
        
        # Store in database
        mongo = current_app.mongo
        result = mongo.db.questions.insert_one(question)
        question['_id'] = str(result.inserted_id)
        
        return jsonify(question), 200
        
    except Exception as e:
        print(f"Error generating current events question: {e}")
        return jsonify({'error': str(e)}), 500

@bp.route('/generate-mcq', methods=['POST'])
@jwt_required()
def generate_mcq():
    """Generate a multiple choice question using AI"""
    try:
        data = request.get_json()
        subject = data.get('subject', 'Mathematics')
        topic = data.get('topic', 'General')
        difficulty = data.get('difficulty', 5)
        
        # Generate question using OpenAI or fallback
        question = question_gen.generate_question(subject, difficulty, topic)
        
        # Ensure it's properly formatted
        if 'type' not in question:
            question['type'] = 'multiple_choice'
        
        # Add metadata
        question['ai_generated'] = True
        question['created_by'] = get_jwt_identity()
        question['created_at'] = datetime.utcnow()
        
        # Store in database
        mongo = current_app.mongo
        result = mongo.db.questions.insert_one(question)
        question['_id'] = str(result.inserted_id)
        
        return jsonify(question), 200
        
    except Exception as e:
        print(f"Error generating MCQ: {e}")
        return jsonify({'error': f'Failed to generate question: {str(e)}'}), 500

@bp.route('/generate-essay-question', methods=['POST'])
@jwt_required()
def generate_essay_question():
    """Generate an essay question using AI"""
    try:
        data = request.get_json()
        subject = data.get('subject', 'Mathematics')
        topic = data.get('topic', 'General')
        difficulty = data.get('difficulty', 5)
        
        # Generate essay-style question
        essay_prompts = {
            'Mathematics': {
                'easy': [
                    f"Explain what {topic} means in simple terms and give one example.",
                    f"Describe how you would use {topic} to solve a basic problem.",
                    f"What is {topic} and why is it important in mathematics?"
                ],
                'medium': [
                    f"Explain the concept of {topic} and provide two real-world applications.",
                    f"Compare and contrast different methods for solving {topic} problems.",
                    f"Describe the relationship between {topic} and other mathematical concepts you have learned."
                ],
                'hard': [
                    f"Analyze the theoretical foundations of {topic} and its implications in advanced mathematics.",
                    f"Critically evaluate different approaches to {topic}. Which is most effective and why?",
                    f"Derive and explain the fundamental principles of {topic}, including proofs where applicable."
                ]
            },
            'Physics': {
                'easy': [
                    f"Describe {topic} in your own words and give an everyday example.",
                    f"What is {topic} and how do we observe it in daily life?",
                    f"Explain the basic principle of {topic} using simple language."
                ],
                'medium': [
                    f"Explain the principles behind {topic} and its significance in physics.",
                    f"Describe an experiment that demonstrates {topic}. What would you expect to observe?",
                    f"How does {topic} relate to the laws of physics? Provide specific examples."
                ],
                'hard': [
                    f"Analyze the mathematical framework underlying {topic} and derive key equations.",
                    f"Design an experiment to test a hypothesis related to {topic}. Include controls and variables.",
                    f"Evaluate the historical development of our understanding of {topic} and current research."
                ]
            },
            'Biology': {
                'easy': [
                    f"What is {topic}? Describe it in your own words.",
                    f"Explain why {topic} is important for living things.",
                    f"Give examples of {topic} that you might see in nature."
                ],
                'medium': [
                    f"Explain how {topic} functions in biological systems and its importance.",
                    f"Compare {topic} in different organisms. What are the similarities and differences?",
                    f"Describe the role of {topic} in maintaining life processes."
                ],
                'hard': [
                    f"Analyze the molecular mechanisms underlying {topic} and recent research findings.",
                    f"Evaluate the evolutionary significance of {topic} across different species.",
                    f"Design an experiment to investigate a specific aspect of {topic} at the cellular level."
                ]
            },
            'Chemistry': {
                'easy': [
                    f"Describe {topic} and give an example from everyday life.",
                    f"What is {topic} and why do chemists study it?",
                    f"Explain {topic} as if you were teaching it to a younger student."
                ],
                'medium': [
                    f"Explain the chemical principles behind {topic} with appropriate examples.",
                    f"How does {topic} relate to chemical bonding and molecular structure?",
                    f"Describe an experiment that demonstrates {topic} and explain the results."
                ],
                'hard': [
                    f"Analyze the thermodynamic and kinetic aspects of {topic}.",
                    f"Evaluate different theoretical models that explain {topic} at the quantum level.",
                    f"Design a research proposal to investigate an unexplored aspect of {topic}."
                ]
            },
            'English': {
                'easy': [
                    f"What is {topic} in literature? Give examples.",
                    f"Explain how authors use {topic} to make their writing better.",
                    f"Describe {topic} and why it's important in writing."
                ],
                'medium': [
                    f"Analyze how {topic} contributes to the effectiveness of literary works.",
                    f"Compare the use of {topic} in two different texts you have studied.",
                    f"Explain the role of {topic} in developing themes and meaning in literature."
                ],
                'hard': [
                    f"Critically evaluate the evolution of {topic} across different literary periods.",
                    f"Analyze how contemporary authors subvert traditional uses of {topic}.",
                    f"Develop an original argument about the significance of {topic} in postmodern literature."
                ]
            },
            'Social Studies': {
                'easy': [
                    f"What is {topic} and why is it important to learn about?",
                    f"Describe {topic} and give an example from history or current events.",
                    f"Explain how {topic} affects people's lives."
                ],
                'medium': [
                    f"Analyze the impact of {topic} on society and provide specific examples.",
                    f"Compare how different cultures or time periods have approached {topic}.",
                    f"Explain the cause and effect relationships involved in {topic}."
                ],
                'hard': [
                    f"Critically evaluate different historical interpretations of {topic}.",
                    f"Analyze the complex factors that have shaped {topic} over time.",
                    f"Develop an argument about the future implications of current trends in {topic}."
                ]
            }
        }
        
        # Determine difficulty category
        if difficulty <= 3:
            diff_category = 'easy'
        elif difficulty <= 7:
            diff_category = 'medium'
        else:
            diff_category = 'hard'
        
        # Get prompts for subject
        subject_prompts = essay_prompts.get(subject, essay_prompts['Mathematics'])
        prompts = subject_prompts[diff_category]
        
        # Select a random prompt
        import random
        question_text = random.choice(prompts)
        
        # Generate key concepts based on topic
        key_concepts = []
        if topic.lower() != 'general':
            key_concepts = [topic]
            # Add related concepts
            if subject == 'Mathematics':
                if 'algebra' in topic.lower():
                    key_concepts.extend(['variables', 'equations', 'solving'])
                elif 'geometry' in topic.lower():
                    key_concepts.extend(['shapes', 'angles', 'measurements'])
                elif 'calculus' in topic.lower():
                    key_concepts.extend(['derivatives', 'integrals', 'limits'])
        
        # Create essay question object
        question = {
            'text': question_text,
            'type': 'essay',
            'difficulty': difficulty,
            'topic': topic,
            'subject': subject,
            'key_concepts': key_concepts,
            'rubric': {
                'content': 'Clear explanation of concepts',
                'understanding': 'Demonstrates understanding of key principles',
                'examples': 'Provides relevant examples',
                'clarity': 'Well-organized and clearly written'
            },
            'min_words': 100 if diff_category == 'easy' else 200 if diff_category == 'medium' else 300,
            'ai_generated': True,
            'created_by': get_jwt_identity(),
            'created_at': datetime.utcnow()
        }
        
        # If using OpenAI, try to get a better question
        if question_gen.client:
            try:
                ai_question = question_gen._generate_with_openai(subject, difficulty, topic)
                if ai_question and 'essay' in ai_question.get('type', ''):
                    question.update(ai_question)
            except Exception as e:
                print(f"OpenAI generation failed, using template: {e}")
        
        # Store in database
        mongo = current_app.mongo
        result = mongo.db.questions.insert_one(question)
        question['_id'] = str(result.inserted_id)
        
        return jsonify(question), 200
        
    except Exception as e:
        print(f"Error generating essay question: {e}")
        return jsonify({'error': f'Failed to generate essay question: {str(e)}'}), 500

@bp.route('/grade-essay', methods=['POST'])
@jwt_required()
def grade_essay_response():
    """Grade an essay response using NLU"""
    try:
        data = request.get_json()
        question = data.get('question', '')
        answer = data.get('answer', '')
        reference_text = data.get('reference_text', '')
        
        result = essay_grader.compare_with_memorization(answer, reference_text)
        
        return jsonify(result), 200
        
    except Exception as e:
        print(f"Error checking memorization: {e}")
        return jsonify({'error': str(e)}), 500
