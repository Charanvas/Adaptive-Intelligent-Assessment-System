import numpy as np
import pandas as pd
from collections import defaultdict
from datetime import datetime

class PerformanceAnalyzer:
    def analyze_student_performance(self, assessments, responses, db):
        """Comprehensive analysis of student performance"""
        analytics = {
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
        }
        
        if not assessments:
            return analytics
        
        # Overall metrics
        total_questions = sum(len(a.get('responses', [])) for a in assessments)
        total_correct = sum(a.get('score', 0) for a in assessments)
        analytics['overall_accuracy'] = (total_correct / total_questions * 100) if total_questions > 0 else 0
        analytics['average_score'] = np.mean([a.get('score', 0) for a in assessments]) if assessments else 0
        
        # Difficulty progression
        all_paths = []
        for assessment in assessments:
            if 'adaptive_path' in assessment and assessment['adaptive_path']:
                all_paths.extend(assessment['adaptive_path'])
        
        if all_paths:
            analytics['difficulty_progression'] = all_paths[-10:]  # Last 10 questions
        
        # Topic performance
        topic_stats = defaultdict(lambda: {'correct': 0, 'total': 0})
        
        for response in responses:
            question = db.questions.find_one({'_id': response['question_id']})
            if question:
                topic = question.get('topic', 'Unknown')
                topic_stats[topic]['total'] += 1
                if response.get('is_correct', False):
                    topic_stats[topic]['correct'] += 1
        
        for topic, stats in topic_stats.items():
            accuracy = (stats['correct'] / stats['total'] * 100) if stats['total'] > 0 else 0
            analytics['topic_performance'][topic] = {
                'accuracy': round(accuracy, 1),
                'total_attempted': stats['total']
            }
            
            # Identify strengths and weaknesses
            if accuracy >= 80 and stats['total'] >= 3:
                analytics['strengths'].append(topic)
            elif accuracy < 50 and stats['total'] >= 3:
                analytics['weaknesses'].append(topic)
        
        # Time analysis
        if responses:
            times = [r.get('time_taken', 30) for r in responses]
            analytics['time_analysis']['average_time_per_question'] = round(np.mean(times), 1)
        
        # Improvement trend
        for i, assessment in enumerate(sorted(assessments, key=lambda x: x.get('started_at', datetime.utcnow()))):
            analytics['improvement_trend'].append({
                'assessment_number': i + 1,
                'score': assessment.get('score', 0),
                'date': assessment.get('started_at', datetime.utcnow()).isoformat() if hasattr(assessment.get('started_at'), 'isoformat') else str(assessment.get('started_at'))
            })
        
        return analytics
    
    def identify_learning_gaps(self, incorrect_responses, db):
        """Identify specific learning gaps from incorrect responses"""
        gaps = defaultdict(lambda: {
            'frequency': 0,
            'topics': set(),
            'difficulty_range': [],
            'examples': []
        })
        
        for response in incorrect_responses:
            question = db.questions.find_one({'_id': response.get('question_id')})
            if question:
                topic = question.get('topic', 'Unknown')
                subject = question.get('subject', 'Unknown')
                
                gap_key = f"{subject}:{topic}"
                gaps[gap_key]['frequency'] += 1
                gaps[gap_key]['topics'].add(topic)
                gaps[gap_key]['difficulty_range'].append(question.get('difficulty', 5))
                
                if len(gaps[gap_key]['examples']) < 3:  # Store up to 3 examples
                    gaps[gap_key]['examples'].append({
                        'question': question.get('text', ''),
                        'student_answer': response.get('answer', 0),
                        'correct_answer': question.get('correct_answer', 0)
                    })
        
        # Convert sets to lists and calculate average difficulty
        formatted_gaps = []
        for gap_key, gap_data in gaps.items():
            subject, topic = gap_key.split(':', 1)
            if gap_data['difficulty_range']:
                formatted_gaps.append({
                    'subject': subject,
                    'topic': topic,
                    'frequency': gap_data['frequency'],
                    'average_difficulty': round(np.mean(gap_data['difficulty_range']), 1),
                    'difficulty_range': [min(gap_data['difficulty_range']), 
                                       max(gap_data['difficulty_range'])],
                    'examples': gap_data['examples']
                })
        
        # Sort by frequency (most problematic first)
        formatted_gaps.sort(key=lambda x: x['frequency'], reverse=True)
        
        return formatted_gaps