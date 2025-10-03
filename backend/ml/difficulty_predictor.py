import numpy as np
from sklearn.ensemble import RandomForestClassifier
import joblib
import os

class DifficultyPredictor:
    def __init__(self):
        self.model = None
        self.model_path = 'ml/models/difficulty_predictor.pkl'
        
        # Load model if exists
        if os.path.exists(self.model_path):
            self.model = joblib.load(self.model_path)
        else:
            # Initialize with default model
            self.model = RandomForestClassifier(n_estimators=100)
    
    def train(self, question_features, student_performances):
        """Train the difficulty predictor model"""
        # Feature extraction
        X = self._extract_features(question_features)
        y = student_performances
        
        # Train model
        self.model.fit(X, y)
        
        # Save model
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        joblib.dump(self.model, self.model_path)
    
    def predict_difficulty(self, question_features):
        """Predict appropriate difficulty for a question"""
        X = self._extract_features([question_features])
        return self.model.predict(X)[0]
    
    def _extract_features(self, questions):
        """Extract features from question data"""
        features = []
        for q in questions:
            feature_vector = [
                len(q.get('text', '')),  # Question length
                len(q.get('options', [])),  # Number of options
                q.get('topic_complexity', 5),  # Topic complexity score
                q.get('keyword_count', 0),  # Technical keywords
            ]
            features.append(feature_vector)
        return np.array(features)