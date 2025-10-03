import os
import json
import random
import numpy as np
from datetime import datetime
import requests
from typing import Dict, List, Optional, Tuple
from transformers import pipeline, AutoTokenizer, AutoModelForSeq2SeqLM
import torch
from PIL import Image
import matplotlib.pyplot as plt
import io
import base64
from newsapi import NewsApiClient

class TransformerQuestionGenerator:
    def __init__(self):
        """Initialize transformer models for question generation"""
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        print(f"Using device: {self.device}")
        
        # Initialize models
        self._init_models()
        
        # News API for current events (optional)
        self.news_api_key = os.getenv('NEWS_API_KEY')
        if self.news_api_key:
            self.newsapi = NewsApiClient(api_key=self.news_api_key)
        
    def _init_models(self):
        """Initialize transformer models"""
        try:
            # Question generation model
            self.qg_model = pipeline(
                "text2text-generation",
                model="mrm8488/t5-base-finetuned-question-generation-ap",
                device=0 if torch.cuda.is_available() else -1
            )
            
            # Text generation for creative questions
            self.text_gen = pipeline(
                "text-generation",
                model="gpt2-medium",
                device=0 if torch.cuda.is_available() else -1
            )
            
            print("Transformer models initialized successfully")
        except Exception as e:
            print(f"Error initializing transformer models: {e}")
            self.qg_model = None
            self.text_gen = None
    
    def generate_multimodal_question(
        self, 
        subject: str, 
        topic: str, 
        difficulty: int,
        include_visual: bool = True
    ) -> Dict:
        """Generate a question with text and visual components"""
        
        question_data = {
            'subject': subject,
            'topic': topic,
            'difficulty': difficulty,
            'type': 'multimodal',
            'components': {}
        }
        
        # Generate base question
        if subject == 'Mathematics':
            question_data = self._generate_math_visual_question(topic, difficulty)
        elif subject == 'Physics':
            question_data = self._generate_physics_visual_question(topic, difficulty)
        elif subject == 'Biology':
            question_data = self._generate_biology_visual_question(topic, difficulty)
        elif subject == 'Chemistry':
            question_data = self._generate_chemistry_visual_question(topic, difficulty)
        else:
            question_data = self._generate_text_only_question(subject, topic, difficulty)
        
        return question_data
    
    def _generate_math_visual_question(self, topic: str, difficulty: int) -> Dict:
        """Generate math questions with graphs/charts"""
        
        if topic == "Geometry" and difficulty >= 4:
            # Generate a geometry problem with visual
            return self._create_geometry_problem_with_visual(difficulty)
        elif topic == "Functions" and difficulty >= 5:
            # Generate function graph problem
            return self._create_function_graph_problem(difficulty)
        elif topic == "Statistics" and difficulty >= 3:
            # Generate statistics chart problem
            return self._create_statistics_chart_problem(difficulty)
        else:
            # Fallback to equation visualization
            return self._create_equation_visual_problem(topic, difficulty)
    
    def _create_geometry_problem_with_visual(self, difficulty: int) -> Dict:
        """Create geometry problem with shape visualization"""
        
        # Create a figure
        fig, ax = plt.subplots(figsize=(6, 6))
        
        if difficulty <= 5:
            # Triangle problem
            points = np.array([[0, 0], [4, 0], [2, 3]])
            triangle = plt.Polygon(points, fill=False, edgecolor='blue', linewidth=2)
            ax.add_patch(triangle)
            
            # Add labels
            ax.text(2, -0.5, 'Base = 4', ha='center')
            ax.text(-0.5, 1.5, 'Height = 3', rotation=70)
            
            ax.set_xlim(-1, 5)
            ax.set_ylim(-1, 4)
            ax.set_aspect('equal')
            ax.grid(True, alpha=0.3)
            ax.set_title('Triangle')
            
            question_text = "Calculate the area of the triangle shown above."
            options = ['6', '12', '7', '10']
            correct_answer = 0
            explanation = "Area of triangle = (1/2) × base × height = (1/2) × 4 × 3 = 6"
            
        else:
            # Complex polygon
            # Create irregular pentagon
            angles = np.linspace(0, 2*np.pi, 6)
            radius = [3, 2.5, 3.2, 2.8, 3.1]
            x = [radius[i] * np.cos(angles[i]) for i in range(5)]
            y = [radius[i] * np.sin(angles[i]) for i in range(5)]
            
            polygon = plt.Polygon(list(zip(x, y)), fill=False, edgecolor='red', linewidth=2)
            ax.add_patch(polygon)
            
            ax.set_xlim(-4, 4)
            ax.set_ylim(-4, 4)
            ax.set_aspect('equal')
            ax.grid(True, alpha=0.3)
            ax.set_title('Irregular Pentagon')
            
            question_text = "The pentagon above is inscribed in a circle. If the circle has radius 3.5, which statement is true?"
            options = [
                'All vertices lie on the circle',
                'The pentagon has area π × 3.5²',
                'The perimeter equals 5 × 3.5',
                'The pentagon is regular'
            ]
            correct_answer = 0
            explanation = "Not all vertices lie exactly on a circle of radius 3.5, as the pentagon is irregular with varying distances from center."
        
        # Convert plot to base64 image
        img_buffer = io.BytesIO()
        plt.savefig(img_buffer, format='png', bbox_inches='tight')
        img_buffer.seek(0)
        img_base64 = base64.b64encode(img_buffer.getvalue()).decode()
        plt.close()
        
        return {
            'text': question_text,
            'options': options,
            'correct_answer': correct_answer,
            'difficulty': difficulty,
            'topic': 'Geometry',
            'subject': 'Mathematics',
            'visual': {
                'type': 'image',
                'data': img_base64,
                'format': 'png'
            },
            'explanation': explanation,
            'type': 'multimodal',
            'generated': True
        }
    
    def _create_function_graph_problem(self, difficulty: int) -> Dict:
        """Create function graph analysis problems"""
        
        fig, ax = plt.subplots(figsize=(8, 6))
        
        x = np.linspace(-5, 5, 1000)
        
        if difficulty <= 6:
            # Quadratic function
            a, b, c = random.choice([(1, -2, -3), (-1, 3, 2), (2, -4, 1)])
            y = a * x**2 + b * x + c
            func_str = f"f(x) = {a}x² + {b}x + {c}"
            
            ax.plot(x, y, 'b-', linewidth=2)
            ax.axhline(y=0, color='k', linestyle='-', alpha=0.3)
            ax.axvline(x=0, color='k', linestyle='-', alpha=0.3)
            ax.grid(True, alpha=0.3)
            ax.set_title(func_str)
            
            # Find x-intercepts
            discriminant = b**2 - 4*a*c
            if discriminant >= 0:
                x1 = (-b + np.sqrt(discriminant)) / (2*a)
                x2 = (-b - np.sqrt(discriminant)) / (2*a)
                question_text = "How many x-intercepts does the function have?"
                if discriminant > 0:
                    correct_answer_text = "2"
                else:
                    correct_answer_text = "1"
            else:
                question_text = "How many x-intercepts does the function have?"
                correct_answer_text = "0"
            
            options = ['0', '1', '2', '3']
            correct_answer = options.index(correct_answer_text)
            
        else:
            # Trigonometric function
            a = random.choice([1, 2, 0.5])
            b = random.choice([1, 2, np.pi])
            y = a * np.sin(b * x)
            func_str = f"f(x) = {a}sin({b}x)"
            
            ax.plot(x, y, 'r-', linewidth=2)
            ax.axhline(y=0, color='k', linestyle='-', alpha=0.3)
            ax.axvline(x=0, color='k', linestyle='-', alpha=0.3)
            ax.grid(True, alpha=0.3)
            ax.set_title(func_str)
            ax.set_ylim(-3, 3)
            
            question_text = "What is the amplitude of this function?"
            options = [str(a/2), str(a), str(a*2), str(a+1)]
            correct_answer = 1
        
        # Convert plot to base64
        img_buffer = io.BytesIO()
        plt.savefig(img_buffer, format='png', bbox_inches='tight')
        img_buffer.seek(0)
        img_base64 = base64.b64encode(img_buffer.getvalue()).decode()
        plt.close()
        
        return {
            'text': question_text,
            'options': options,
            'correct_answer': correct_answer,
            'difficulty': difficulty,
            'topic': 'Functions',
            'subject': 'Mathematics',
            'visual': {
                'type': 'image',
                'data': img_base64,
                'format': 'png'
            },
            'explanation': f"Looking at the graph of {func_str}, {options[correct_answer]} is the correct answer.",
            'type': 'multimodal',
            'generated': True
        }
    
    def generate_cross_subject_question(self, subjects: List[str], difficulty: int) -> Dict:
        """Generate questions that integrate multiple subjects"""
        
        if 'Physics' in subjects and 'Mathematics' in subjects:
            return self._generate_physics_math_integration(difficulty)
        elif 'Chemistry' in subjects and 'Mathematics' in subjects:
            return self._generate_chemistry_math_integration(difficulty)
        elif 'Biology' in subjects and 'Chemistry' in subjects:
            return self._generate_biology_chemistry_integration(difficulty)
        else:
            # Default cross-subject
            return self._generate_general_integration(subjects, difficulty)
    
    def _generate_physics_math_integration(self, difficulty: int) -> Dict:
        """Generate physics problems requiring mathematical analysis"""
        
        templates = [
            {
                'context': """A projectile is launched at angle θ = 45° with initial velocity v₀ = 20 m/s. 
                The trajectory follows the equation y = x - (g*x²)/(2*v₀²*cos²θ), where g = 9.8 m/s².""",
                'question': "At what horizontal distance does the projectile return to ground level?",
                'solution_method': 'quadratic',
                'difficulty_range': (5, 8)
            },
            {
                'context': """A pendulum's motion is described by the equation θ(t) = A*sin(ωt), 
                where A = 0.1 rad and ω = 2π/T with period T = 2 seconds.""",
                'question': "What is the maximum angular velocity of the pendulum?",
                'solution_method': 'derivative',
                'difficulty_range': (6, 9)
            }
        ]
        
        template = random.choice([t for t in templates if t['difficulty_range'][0] <= difficulty <= t['difficulty_range'][1]])
        
        # Calculate answer based on template
        if template['solution_method'] == 'quadratic':
            # For projectile: Range = v₀²sin(2θ)/g
            answer = round((20**2 * np.sin(np.radians(90))) / 9.8, 1)
            options = [str(answer), str(answer-5), str(answer+5), str(answer+10)]
        else:
            # For pendulum: max angular velocity = A*ω
            answer = round(0.1 * 2 * np.pi / 2, 3)
            options = [str(answer), str(answer*2), str(answer/2), str(answer+0.1)]
        
        random.shuffle(options)
        
        return {
            'text': template['context'] + "\n\n" + template['question'],
            'options': options,
            'correct_answer': options.index(str(answer)),
            'difficulty': difficulty,
            'topic': 'Physics-Mathematics Integration',
            'subject': 'Cross-Subject',
            'type': 'integrated',
            'subjects_integrated': ['Physics', 'Mathematics'],
            'explanation': f"This problem requires applying mathematical techniques to solve a physics problem.",
            'generated': True
        }
    
    def generate_current_events_question(self, subject: str, difficulty: int) -> Dict:
        """Generate questions based on current events"""
        
        if not self.news_api_key:
            return self._generate_timeless_current_event_question(subject, difficulty)
        
        try:
            # Fetch recent news related to subject
            if subject == 'Science':
                news = self.newsapi.get_everything(q='scientific discovery', language='en', sort_by='relevancy')
            elif subject == 'Social Studies':
                news = self.newsapi.get_top_headlines(language='en', category='general')
            else:
                news = self.newsapi.get_everything(q=subject.lower(), language='en', sort_by='relevancy')
            
            if news['articles']:
                article = news['articles'][0]
                return self._create_news_based_question(article, subject, difficulty)
            
        except Exception as e:
            print(f"News API error: {e}")
        
        return self._generate_timeless_current_event_question(subject, difficulty)
    
    def _generate_timeless_current_event_question(self, subject: str, difficulty: int) -> Dict:
        """Generate current event style questions without real-time data"""
        
        templates = {
            'Science': [
                {
                    'context': "Recent advances in renewable energy have made solar panels more efficient.",
                    'question': "Which factor most contributes to improved solar panel efficiency?",
                    'options': ["Better semiconductor materials", "Larger panel sizes", "Brighter sunlight", "Lower costs"],
                    'answer': 0
                }
            ],
            'Social Studies': [
                {
                    'context': "Global climate agreements aim to reduce carbon emissions.",
                    'question': "What is the primary goal of international climate agreements?",
                    'options': ["Limit global temperature rise", "Increase fossil fuel use", "Reduce solar energy", "Stop all emissions immediately"],
                    'answer': 0
                }
            ]
        }
        
        template_list = templates.get(subject, templates['Science'])
        template = random.choice(template_list)
        
        return {
            'text': template['context'] + "\n\n" + template['question'],
            'options': template['options'],
            'correct_answer': template['answer'],
            'difficulty': difficulty,
            'topic': 'Current Events',
            'subject': subject,
            'type': 'current_events',
            'explanation': "This question relates to contemporary issues and developments.",
            'generated': True
        }