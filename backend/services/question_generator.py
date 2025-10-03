import os
import json
import random
from typing import List, Dict, Optional
import openai
from openai import OpenAI
import time

class QuestionGenerator:
    def __init__(self):
        self.api_key = os.getenv('OPENAI_API_KEY')
        if self.api_key:
            try:
                self.client = OpenAI(api_key=self.api_key)
            except Exception as e:
                print(f"Failed to initialize OpenAI client: {e}")
                self.client = None
        else:
            self.client = None
            print("WARNING: OpenAI API key not found. Using fallback questions.")
    
    def generate_question(self, subject: str, difficulty: int, topic: Optional[str] = None) -> Dict:
        """Generate a question using OpenAI API or fallback templates"""
        
        # Try OpenAI API first if available
        if self.client:
            try:
                return self._generate_with_openai(subject, difficulty, topic)
            except Exception as e:
                print(f"OpenAI API error: {e}")
        
        # Fallback to enhanced template-based generation
        return self._generate_from_template(subject, difficulty)
    
    def _generate_from_template(self, subject: str, difficulty: int) -> Dict:
        """Enhanced fallback template-based generation for each subject"""
        templates = {
            'Mathematics': self._enhanced_math_template,
            'Physics': self._enhanced_physics_template,
            'Biology': self._enhanced_biology_template,
            'Chemistry': self._enhanced_chemistry_template,
            'English': self._enhanced_english_template,
            'Social Studies': self._enhanced_social_template
        }
        
        generator = templates.get(subject, self._enhanced_math_template)
        return generator(difficulty)
    
    def _enhanced_math_template(self, difficulty: int) -> Dict:
        """Generate varied math questions based on difficulty"""
        timestamp = int(time.time() * 1000) % 10000
        
        if difficulty <= 3:  # Easy
            templates = [
                lambda: self._generate_addition(10, 99),
                lambda: self._generate_subtraction(20, 99),
                lambda: self._generate_multiplication(2, 12),
                lambda: self._generate_division(2, 12),
            ]
        elif difficulty <= 6:  # Medium
            templates = [
                lambda: self._generate_linear_equation(),
                lambda: self._generate_quadratic(),
                lambda: self._generate_percentage(),
                lambda: self._generate_fraction(),
                lambda: self._generate_geometry(),
            ]
        else:  # Hard
            templates = [
                lambda: self._generate_calculus_derivative(),
                lambda: self._generate_calculus_integral(),
                lambda: self._generate_trigonometry(),
                lambda: self._generate_logarithm(),
                lambda: self._generate_complex_algebra(),
            ]
        
        return random.choice(templates)()
    
    def _generate_addition(self, min_val, max_val):
        a = random.randint(min_val, max_val)
        b = random.randint(min_val, max_val)
        answer = a + b
        
        options = self._generate_numeric_options(answer, 4)
        
        return {
            'text': f'Calculate: {a} + {b} = ?',
            'options': options,
            'correct_answer': options.index(str(answer)),
            'difficulty': 1,
            'topic': 'Basic Arithmetic',
            'subject': 'Mathematics',
            'generated': True,
            'explanation': f'{a} + {b} = {answer}'
        }
    
    def _generate_subtraction(self, min_val, max_val):
        a = random.randint(min_val, max_val)
        b = random.randint(min_val, min(a, max_val))
        answer = a - b
        
        options = self._generate_numeric_options(answer, 4)
        
        return {
            'text': f'Calculate: {a} - {b} = ?',
            'options': options,
            'correct_answer': options.index(str(answer)),
            'difficulty': 1,
            'topic': 'Basic Arithmetic',
            'subject': 'Mathematics',
            'generated': True,
            'explanation': f'{a} - {b} = {answer}'
        }
    
    def _generate_multiplication(self, min_val, max_val):
        a = random.randint(min_val, max_val)
        b = random.randint(min_val, max_val)
        answer = a * b
        
        options = self._generate_numeric_options(answer, 4)
        
        return {
            'text': f'Calculate: {a} × {b} = ?',
            'options': options,
            'correct_answer': options.index(str(answer)),
            'difficulty': 2,
            'topic': 'Multiplication',
            'subject': 'Mathematics',
            'generated': True,
            'explanation': f'{a} × {b} = {answer}'
        }
    
    def _generate_linear_equation(self):
        a = random.randint(2, 10)
        b = random.randint(1, 20)
        x = random.randint(1, 15)
        c = a * x + b
        
        options = self._generate_numeric_options(x, 4)
        
        return {
            'text': f'Solve for x: {a}x + {b} = {c}',
            'options': options,
            'correct_answer': options.index(str(x)),
            'difficulty': 5,
            'topic': 'Linear Equations',
            'subject': 'Mathematics',
            'generated': True,
            'explanation': f'Subtract {b} from both sides: {a}x = {c-b}, then divide by {a}: x = {x}'
        }
    
    def _generate_percentage(self):
        base = random.randint(50, 500)
        percent = random.choice([10, 15, 20, 25, 30, 40, 50, 60, 75])
        answer = base * percent // 100
        
        options = self._generate_numeric_options(answer, 4)
        
        return {
            'text': f'What is {percent}% of {base}?',
            'options': options,
            'correct_answer': options.index(str(answer)),
            'difficulty': 4,
            'topic': 'Percentages',
            'subject': 'Mathematics',
            'generated': True,
            'explanation': f'{percent}% of {base} = {base} × {percent}/100 = {answer}'
        }
    
    def _generate_calculus_derivative(self):
        templates = [
            {
                'coeffs': [random.randint(1, 5), random.randint(1, 10), random.randint(1, 20)],
                'template': lambda c: f'Find the derivative of {c[0]}x² + {c[1]}x + {c[2]}',
                'answer': lambda c: f'{2*c[0]}x + {c[1]}',
                'options_gen': lambda c, ans: [ans, f'{2*c[0]}x - {c[1]}', f'{c[0]}x + {c[1]}', f'{2*c[0]}x + {c[2]}']
            },
            {
                'coeffs': [random.randint(1, 4), random.randint(2, 8)],
                'template': lambda c: f'Find the derivative of {c[0]}x³ - {c[1]}x',
                'answer': lambda c: f'{3*c[0]}x² - {c[1]}',
                'options_gen': lambda c, ans: [ans, f'{3*c[0]}x² + {c[1]}', f'{c[0]}x² - {c[1]}', f'{3*c[0]}x - {c[1]}']
            }
        ]
        chosen = random.choice(templates)
        coeffs = chosen['coeffs']
        question_text = chosen['template'](coeffs)
        answer = chosen['answer'](coeffs)
        options = chosen['options_gen'](coeffs, answer)
        
        random.shuffle(options)
        
        return {
            'text': question_text,
            'options': options,
            'correct_answer': options.index(answer),
            'difficulty': 8,
            'topic': 'Calculus - Derivatives',
            'subject': 'Mathematics',
            'generated': True,
            'explanation': f'Using the power rule, the derivative is {answer}'
        }
    
    def _generate_quadratic(self):
        # Generate quadratic equation ax² + bx + c = 0
        x1 = random.randint(-5, 5)
        x2 = random.randint(-5, 5)
        a = 1
        b = -(x1 + x2)
        c = x1 * x2
        
        # Format the equation
        equation = f"x²"
        if b != 0:
            equation += f" {'+' if b > 0 else '-'} {abs(b)}x"
        if c != 0:
            equation += f" {'+' if c > 0 else '-'} {abs(c)}"
        equation += " = 0"
        
        # Generate answer options
        solutions = sorted([x1, x2])
        answer = f"x = {solutions[0]} or x = {solutions[1]}" if solutions[0] != solutions[1] else f"x = {solutions[0]}"
        
        wrong_answers = []
        for _ in range(3):
            w1 = x1 + random.randint(-2, 2)
            w2 = x2 + random.randint(-2, 2)
            if w1 != x1 or w2 != x2:
                ws = sorted([w1, w2])
                wrong = f"x = {ws[0]} or x = {ws[1]}" if ws[0] != ws[1] else f"x = {ws[0]}"
                if wrong not in wrong_answers and wrong != answer:
                    wrong_answers.append(wrong)
        
        options = [answer] + wrong_answers[:3]
        random.shuffle(options)
        
        return {
            'text': f'Solve the quadratic equation: {equation}',
            'options': options,
            'correct_answer': options.index(answer),
            'difficulty': 6,
            'topic': 'Quadratic Equations',
            'subject': 'Mathematics',
            'generated': True,
            'explanation': f'Factoring or using the quadratic formula gives {answer}'
        }
    
    def _generate_geometry(self):
        shapes = [
            {
                'name': 'rectangle',
                'dims': lambda: (random.randint(3, 15), random.randint(3, 15)),
                'question': lambda l, w: f'What is the area of a rectangle with length {l} and width {w}?',
                'answer': lambda l, w: l * w,
                'unit': 'square units'
            },
            {
                'name': 'circle',
                'dims': lambda: (random.randint(3, 10),),
                'question': lambda r: f'What is the area of a circle with radius {r}? (Use π ≈ 3.14)',
                'answer': lambda r: round(3.14 * r * r, 2),
                'unit': 'square units'
            },
            {
                'name': 'triangle',
                'dims': lambda: (random.randint(4, 12), random.randint(3, 10)),
                'question': lambda b, h: f'What is the area of a triangle with base {b} and height {h}?',
                'answer': lambda b, h: b * h / 2,
                'unit': 'square units'
            }
        ]
        
        shape = random.choice(shapes)
        dims = shape['dims']()
        question = shape['question'](*dims)
        answer = shape['answer'](*dims)
        
        # Generate options
        if isinstance(answer, float):
            options = self._generate_float_options(answer, 4)
        else:
            options = self._generate_numeric_options(answer, 4)
        
        return {
            'text': question,
            'options': [f"{opt} {shape['unit']}" for opt in options],
            'correct_answer': options.index(str(answer) if isinstance(answer, int) else f"{answer:.2f}"),
            'difficulty': 5,
            'topic': 'Geometry - Area',
            'subject': 'Mathematics',
            'generated': True,
            'explanation': f'The area is {answer} {shape["unit"]}'
        }
    
    def _generate_fraction(self):
        # Generate fraction addition/subtraction
        n1, d1 = random.randint(1, 9), random.randint(2, 9)
        n2, d2 = random.randint(1, 9), random.randint(2, 9)
        
        operation = random.choice(['+', '-'])
        
        # Calculate result
        if operation == '+':
            num = n1 * d2 + n2 * d1
            denom = d1 * d2
        else:
            num = n1 * d2 - n2 * d1
            denom = d1 * d2
        
        # Simplify
        from math import gcd
        g = gcd(abs(num), denom)
        num //= g
        denom //= g
        
        answer = f"{num}/{denom}" if denom != 1 else str(num)
        
        # Generate wrong options
        options = [answer]
        for _ in range(3):
            wrong_num = num + random.randint(-3, 3)
            wrong_denom = denom + random.randint(-2, 2)
            if wrong_denom <= 0:
                wrong_denom = denom
            if wrong_num != num or wrong_denom != denom:
                wrong = f"{wrong_num}/{wrong_denom}" if wrong_denom != 1 else str(wrong_num)
                if wrong not in options:
                    options.append(wrong)
        
        random.shuffle(options)
        
        return {
            'text': f'Calculate: {n1}/{d1} {operation} {n2}/{d2} = ?',
            'options': options[:4],
            'correct_answer': options[:4].index(answer),
            'difficulty': 6,
            'topic': 'Fractions',
            'subject': 'Mathematics',
            'generated': True,
            'explanation': f'Finding common denominator and calculating gives {answer}'
        }
    
    def _generate_calculus_integral(self):
        templates = [
            {
                'coeffs': [random.randint(2, 6), random.randint(1, 10)],
                'template': lambda c: f'Find ∫({c[0]}x + {c[1]})dx',
                'answer': lambda c: f'{c[0]}x²/2 + {c[1]}x + C',
                'display_answer': lambda c: f'{c[0]/2:.0f}x² + {c[1]}x + C' if c[0] % 2 == 0 else f'{c[0]}x²/2 + {c[1]}x + C'
            },
            {
                'coeffs': [random.randint(1, 4)],
                'template': lambda c: f'Find ∫{c[0]}x²dx',
                'answer': lambda c: f'{c[0]}x³/3 + C',
                'display_answer': lambda c: f'{c[0]}x³/3 + C'
            }
        ]
        
        chosen = random.choice(templates)
        coeffs = chosen['coeffs']
        question = chosen['template'](coeffs)
        answer = chosen['display_answer'](coeffs)
        
        # Generate wrong options
        options = [answer]
        variations = [
            lambda c: f'{c[0]}x² + {c[1] if len(c) > 1 else 0}x + C',
            lambda c: f'{c[0]*2}x² + {c[1] if len(c) > 1 else 0} + C',
            lambda c: f'{c[0]}x + C'
        ]
        
        for var in variations:
            try:
                wrong = var(coeffs)
                if wrong != answer and wrong not in options:
                    options.append(wrong)
            except:
                pass
        
        random.shuffle(options)
        
        return {
            'text': question,
            'options': options[:4],
            'correct_answer': options[:4].index(answer),
            'difficulty': 8,
            'topic': 'Calculus - Integration',
            'subject': 'Mathematics',
            'generated': True,
            'explanation': f'Using the power rule for integration, the answer is {answer}'
        }
    
    def _generate_trigonometry(self):
        angles = {
            0: {'sin': 0, 'cos': 1, 'tan': 0},
            30: {'sin': 0.5, 'cos': 0.866, 'tan': 0.577},
            45: {'sin': 0.707, 'cos': 0.707, 'tan': 1},
            60: {'sin': 0.866, 'cos': 0.5, 'tan': 1.732},
            90: {'sin': 1, 'cos': 0, 'tan': 'undefined'},
            180: {'sin': 0, 'cos': -1, 'tan': 0},
            270: {'sin': -1, 'cos': 0, 'tan': 'undefined'}
        }
        
        angle = random.choice(list(angles.keys()))
        func = random.choice(['sin', 'cos', 'tan'])
        
        if angles[angle][func] == 'undefined':
            answer = 'undefined'
            options = ['undefined', '0', '1', '∞']
        else:
            value = angles[angle][func]
            if value == int(value):
                answer = str(int(value))
            else:
                answer = f"{value:.3f}"
            
            # Generate close options
            options = [answer]
            for _ in range(3):
                if isinstance(value, (int, float)):
                    wrong = value + random.uniform(-0.2, 0.2)
                    if abs(wrong) < 0.001:
                        wrong = 0
                    wrong_str = f"{wrong:.3f}" if wrong != int(wrong) else str(int(wrong))
                    if wrong_str != answer and wrong_str not in options:
                        options.append(wrong_str)
        
        random.shuffle(options)
        
        return {
            'text': f'What is {func}({angle}°)?',
            'options': options[:4],
            'correct_answer': options[:4].index(answer),
            'difficulty': 7,
            'topic': 'Trigonometry',
            'subject': 'Mathematics',
            'generated': True,
            'explanation': f'{func}({angle}°) = {answer}'
        }
    
    def _generate_logarithm(self):
        bases = [2, 10, 'e']
        base = random.choice(bases)
        
        if base == 2:
            power = random.randint(1, 5)
            value = 2 ** power
            answer = power
        elif base == 10:
            power = random.randint(1, 3)
            value = 10 ** power
            answer = power
        else:  # base e
            value = 'e'
            answer = 1
        
        if base == 'e':
            question = f'What is ln({value})?'
        else:
            question = f'What is log_{base}({value})?'
        
        options = self._generate_numeric_options(answer, 4)
        
        return {
            'text': question,
            'options': options,
            'correct_answer': options.index(str(answer)),
            'difficulty': 8,
            'topic': 'Logarithms',
            'subject': 'Mathematics',
            'generated': True,
            'explanation': f'Since {base}^{answer} = {value}, the logarithm is {answer}'
        }
    
    def _generate_complex_algebra(self):
        # System of equations
        a1, b1 = random.randint(1, 5), random.randint(1, 5)
        a2, b2 = random.randint(1, 5), random.randint(1, 5)
        
        # Ensure non-parallel lines
        while a1 * b2 == a2 * b1:
            b2 = random.randint(1, 5)
        
        x = random.randint(1, 10)
        y = random.randint(1, 10)
        
        c1 = a1 * x + b1 * y
        c2 = a2 * x + b2 * y
        
        question = f'Solve the system:\n{a1}x + {b1}y = {c1}\n{a2}x + {b2}y = {c2}'
        answer = f'x = {x}, y = {y}'
        
        # Generate wrong options
        options = [answer]
        for _ in range(3):
            wx = x + random.randint(-2, 2)
            wy = y + random.randint(-2, 2)
            if wx != x or wy != y:
                wrong = f'x = {wx}, y = {wy}'
                if wrong not in options:
                    options.append(wrong)
        
        random.shuffle(options)
        
        return {
            'text': question,
            'options': options[:4],
            'correct_answer': options[:4].index(answer),
            'difficulty': 9,
            'topic': 'Systems of Equations',
            'subject': 'Mathematics',
            'generated': True,
            'explanation': f'Solving by substitution or elimination gives {answer}'
        }
    
    # Enhanced templates for other subjects
    def _enhanced_physics_template(self, difficulty: int) -> Dict:
        if difficulty <= 3:
            questions = [
                self._generate_basic_physics(),
                self._generate_units_physics()
            ]
        elif difficulty <= 6:
            questions = [
                self._generate_kinematics(),
                self._generate_energy_physics()
            ]
        else:
            questions = [
                self._generate_advanced_physics()
            ]
        
        return random.choice(questions)()
    
    def _generate_basic_physics(self):
        questions = [
            {
                'q': 'Which of the following is a vector quantity?',
                'options': ['Temperature', 'Mass', 'Velocity', 'Time'],
                'answer': 'Velocity',
                'explanation': 'Velocity is a vector quantity as it has both magnitude and direction.'
            },
            {
                'q': 'What is the SI unit of energy?',
                'options': ['Newton', 'Joule', 'Watt', 'Pascal'],
                'answer': 'Joule',
                'explanation': 'The Joule (J) is the SI unit of energy, equal to kg⋅m²/s².'
            },
            {
                'q': 'Which law states that every action has an equal and opposite reaction?',
                'options': ["Newton's First Law", "Newton's Second Law", "Newton's Third Law", "Law of Conservation"],
                'answer': "Newton's Third Law",
                'explanation': "Newton's Third Law states that for every action, there is an equal and opposite reaction."
            }
        ]
        
        q = random.choice(questions)
        options = q['options'][:]
        random.shuffle(options)
        
        return {
            'text': q['q'],
            'options': options,
            'correct_answer': options.index(q['answer']),
            'difficulty': 2,
            'topic': 'Basic Physics',
            'subject': 'Physics',
            'generated': True,
            'explanation': q['explanation']
        }
    
    def _generate_kinematics(self):
        # Generate motion problems
        v0 = random.randint(0, 30)
        a = random.randint(2, 10)
        t = random.randint(2, 8)
        
        final_velocity = v0 + a * t
        distance = v0 * t + 0.5 * a * t * t
        
        problems = [
            {
                'text': f'A car starts from rest and accelerates at {a} m/s² for {t} seconds. What is its final velocity?',
                'answer': v0 + a * t,
                'unit': 'm/s',
                'formula': 'v = v₀ + at'
            },
            {
                'text': f'An object moving at {v0} m/s accelerates at {a} m/s² for {t} seconds. How far does it travel?',
                'answer': int(distance),
                'unit': 'm',
                'formula': 's = v₀t + ½at²'
            }
        ]
        
        problem = random.choice(problems)
        answer = problem['answer']
        
        options = self._generate_numeric_options(answer, 4)
        options = [f"{opt} {problem['unit']}" for opt in options]
        
        return {
            'text': problem['text'],
            'options': options,
            'correct_answer': options.index(f"{answer} {problem['unit']}"),
            'difficulty': 5,
            'topic': 'Kinematics',
            'subject': 'Physics',
            'generated': True,
            'explanation': f"Using {problem['formula']}, the answer is {answer} {problem['unit']}"
        }
    
    def _enhanced_biology_template(self, difficulty: int) -> Dict:
        if difficulty <= 3:
            return self._generate_basic_biology()
        elif difficulty <= 6:
            return self._generate_intermediate_biology()
        else:
            return self._generate_advanced_biology()
    
    def _generate_basic_biology(self):
        questions = [
            {
                'q': 'Which process do plants use to convert light energy into chemical energy?',
                'options': ['Respiration', 'Photosynthesis', 'Fermentation', 'Digestion'],
                'answer': 'Photosynthesis',
                'topic': 'Plant Biology'
            },
            {
                'q': 'What type of cell lacks a nucleus?',
                'options': ['Prokaryotic', 'Eukaryotic', 'Plant', 'Animal'],
                'answer': 'Prokaryotic',
                'topic': 'Cell Biology'
            },
            {
                'q': 'Which organ system is responsible for transporting oxygen throughout the body?',
                'options': ['Digestive', 'Respiratory', 'Circulatory', 'Nervous'],
                'answer': 'Circulatory',
                'topic': 'Human Biology'
            }
        ]
        
        q = random.choice(questions)
        options = q['options'][:]
        random.shuffle(options)
        
        return {
            'text': q['q'],
            'options': options,
            'correct_answer': options.index(q['answer']),
            'difficulty': 2,
            'topic': q['topic'],
            'subject': 'Biology',
            'generated': True,
            'explanation': f'The correct answer is {q["answer"]}.'
        }
    
    def _enhanced_chemistry_template(self, difficulty: int) -> Dict:
        if difficulty <= 3:
            return self._generate_basic_chemistry()
        elif difficulty <= 6:
            return self._generate_intermediate_chemistry()
        else:
            return self._generate_advanced_chemistry()
    
    def _generate_basic_chemistry(self):
        questions = [
            {
                'q': 'What is the chemical symbol for Gold?',
                'options': ['Go', 'Gd', 'Au', 'Ag'],
                'answer': 'Au',
                'explanation': 'Au comes from the Latin word "aurum" meaning gold.'
            },
            {
                'q': 'How many hydrogen atoms are in a molecule of water (H₂O)?',
                'options': ['1', '2', '3', '4'],
                'answer': '2',
                'explanation': 'H₂O contains 2 hydrogen atoms and 1 oxygen atom.'
            },
            {
                'q': 'What is the pH value of pure water at 25°C?',
                'options': ['0', '7', '14', '10'],
                'answer': '7',
                'explanation': 'Pure water is neutral with a pH of 7.'
            }
        ]
        
        q = random.choice(questions)
        options = q['options'][:]
        random.shuffle(options)
        
        return {
            'text': q['q'],
            'options': options,
            'correct_answer': options.index(q['answer']),
            'difficulty': 2,
            'topic': 'Basic Chemistry',
            'subject': 'Chemistry',
            'generated': True,
            'explanation': q['explanation']
        }
    
    def _enhanced_english_template(self, difficulty: int) -> Dict:
        if difficulty <= 3:
            return self._generate_basic_english()
        elif difficulty <= 6:
            return self._generate_intermediate_english()
        else:
            return self._generate_advanced_english()
    
    def _generate_basic_english(self):
        questions = [
            {
                'q': 'Which word is a verb in the sentence: "The cat quickly ran home"?',
                'options': ['cat', 'quickly', 'ran', 'home'],
                'answer': 'ran',
                'topic': 'Parts of Speech'
            },
            {
                'q': 'What is the plural form of "mouse"?',
                'options': ['mouses', 'mice', 'mices', 'mouse'],
                'answer': 'mice',
                'topic': 'Grammar'
            },
            {
                'q': 'Which punctuation mark ends an interrogative sentence?',
                'options': ['Period', 'Comma', 'Question mark', 'Exclamation mark'],
                'answer': 'Question mark',
                'topic': 'Punctuation'
            }
        ]
        
        q = random.choice(questions)
        options = q['options'][:]
        random.shuffle(options)
        
        return {
            'text': q['q'],
            'options': options,
            'correct_answer': options.index(q['answer']),
            'difficulty': 2,
            'topic': q['topic'],
            'subject': 'English',
            'generated': True,
            'explanation': f'The correct answer is {q["answer"]}.'
        }
    
    def _enhanced_social_template(self, difficulty: int) -> Dict:
        if difficulty <= 3:
            return self._generate_basic_social()
        elif difficulty <= 6:
            return self._generate_intermediate_social()
        else:
            return self._generate_advanced_social()
    
    def _generate_basic_social(self):
        questions = [
            {
                'q': 'Which continent is Egypt located in?',
                'options': ['Asia', 'Africa', 'Europe', 'South America'],
                'answer': 'Africa',
                'topic': 'Geography'
            },
            {
                'q': 'How many branches does the U.S. government have?',
                'options': ['Two', 'Three', 'Four', 'Five'],
                'answer': 'Three',
                'topic': 'Government'
            },
            {
                'q': 'Which ocean is the smallest?',
                'options': ['Atlantic', 'Pacific', 'Indian', 'Arctic'],
                'answer': 'Arctic',
                'topic': 'Geography'
            }
        ]
        
        q = random.choice(questions)
        options = q['options'][:]
        random.shuffle(options)
        
        return {
            'text': q['q'],
            'options': options,
            'correct_answer': options.index(q['answer']),
            'difficulty': 2,
            'topic': q['topic'],
            'subject': 'Social Studies',
            'generated': True,
            'explanation': f'The correct answer is {q["answer"]}.'
        }
    
    # Utility methods
    def _generate_numeric_options(self, correct_answer, count):
        """Generate numeric options including the correct answer"""
        options = [str(correct_answer)]
        
        # Generate wrong answers
        ranges = [
            (-10, -1), (1, 10),  # Close range
            (-20, -11), (11, 20),  # Medium range
            (-50, -21), (21, 50)   # Far range
        ]
        
        attempts = 0
        while len(options) < count and attempts < 20:
            range_choice = random.choice(ranges)
            offset = random.randint(range_choice[0], range_choice[1])
            wrong_answer = correct_answer + offset
            
            if str(wrong_answer) not in options and wrong_answer >= 0:
                options.append(str(wrong_answer))
            
            attempts += 1
        
        # If still need more options, add some calculated ones
        while len(options) < count:
            multiplier = random.choice([0.5, 2, 0.75, 1.5])
            wrong = int(correct_answer * multiplier)
            if str(wrong) not in options and wrong != correct_answer:
                options.append(str(wrong))
        
        return options[:count]
    
    def _generate_float_options(self, correct_answer, count):
        """Generate float options including the correct answer"""
        options = [f"{correct_answer:.2f}"]
        
        # Generate variations
        for _ in range(count - 1):
            variation = correct_answer * random.uniform(0.7, 1.3)
            if abs(variation - correct_answer) > 0.01:
                options.append(f"{variation:.2f}")
        
        return list(set(options))[:count]
    
    # Methods for other difficulty levels
    def _generate_intermediate_biology(self):
        return self._generate_basic_biology()  # Placeholder
    
    def _generate_advanced_biology(self):
        return self._generate_basic_biology()  # Placeholder
    
    def _generate_intermediate_chemistry(self):
        return self._generate_basic_chemistry()  # Placeholder
    
    def _generate_advanced_chemistry(self):
        return self._generate_basic_chemistry()  # Placeholder
    
    def _generate_intermediate_english(self):
        return self._generate_basic_english()  # Placeholder
    
    def _generate_advanced_english(self):
        return self._generate_basic_english()  # Placeholder
    
    def _generate_intermediate_social(self):
        return self._generate_basic_social()  # Placeholder
    
    def _generate_advanced_social(self):
        return self._generate_basic_social()  # Placeholder
    
    def _generate_units_physics(self):
        return self._generate_basic_physics()  # Placeholder
    
    def _generate_energy_physics(self):
        return self._generate_kinematics()  # Placeholder
    
    def _generate_advanced_physics(self):
        return self._generate_kinematics()  # Placeholder
    
    def _generate_division(self, min_val, max_val):
        """Generate division problems"""
        b = random.randint(min_val, max_val)
        answer = random.randint(min_val, max_val)
        a = b * answer
        
        options = self._generate_numeric_options(answer, 4)
        
        return {
            'text': f'Calculate: {a} ÷ {b} = ?',
            'options': options,
            'correct_answer': options.index(str(answer)),
            'difficulty': 2,
            'topic': 'Division',
            'subject': 'Mathematics',
            'generated': True,
            'explanation': f'{a} ÷ {b} = {answer}'
        }
    
    def _generate_with_openai(self, subject: str, difficulty: int, topic: Optional[str]) -> Dict:
        """Generate question using OpenAI API - stub for when API is available"""
        # This will only be called if self.client is not None
        # For now, fall back to template
        return self._generate_from_template(subject, difficulty)