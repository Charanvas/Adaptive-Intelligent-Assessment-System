"""Initialize and download ML models on first run"""
import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from ml.transformer_question_generator import TransformerQuestionGenerator
from ml.nlu_essay_grader import NLUEssayGrader

print("Initializing ML models... This may take a few minutes on first run.")

# Initialize models to trigger downloads
try:
    print("Loading transformer models...")
    transformer_gen = TransformerQuestionGenerator()
    print("✓ Transformer models loaded")
    
    print("Loading NLU models...")
    essay_grader = NLUEssayGrader()
    print("✓ NLU models loaded")
    
    print("\nAll models initialized successfully!")
    
except Exception as e:
    print(f"\nError initializing models: {e}")
    print("The system will still work with fallback options.")