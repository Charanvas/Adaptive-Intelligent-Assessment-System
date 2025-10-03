from pymongo import MongoClient
from werkzeug.security import generate_password_hash
from models.user import User
from models.question import Question
from config import Config
import random
from datetime import datetime

def seed_database():
    client = MongoClient(Config.MONGO_URI)
    db = client.adaptive_assessment
    
    # Clear existing data
    print("Clearing existing data...")
    db.users.delete_many({})
    db.questions.delete_many({})
    db.assessments.delete_many({})
    db.responses.delete_many({})
    
    print("Seeding users...")
    # Create sample users
    users_data = [
        {
            'email': 'teacher@example.com',
            'password': 'teacher123',
            'name': 'Teacher Demo',
            'role': 'teacher'
        },
        {
            'email': 'student1@example.com',
            'password': 'student123',
            'name': 'Student One',
            'role': 'student'
        },
        {
            'email': 'student2@example.com',
            'password': 'student123',
            'name': 'Student Two',
            'role': 'student'
        }
    ]
    
    for user_data in users_data:
        user = User(
            email=user_data['email'],
            password_hash=generate_password_hash(user_data['password']),
            name=user_data['name'],
            role=user_data['role']
        )
        result = db.users.insert_one(user.to_dict())
        print(f"Created user: {user_data['email']} with password: {user_data['password']}")
    
    print("\nSeeding high-quality questions for all subjects...")
    
    # Define comprehensive questions for each subject
    subjects_questions = {
        'Mathematics': [
            # Easy (1-3)
            {
                'text': 'What is 15 + 27?',
                'options': ['32', '42', '52', '62'],
                'correct_answer': 1,
                'difficulty': 1,
                'topic': 'Basic Arithmetic',
                'explanation': '15 + 27 = 42. Add the tens: 10 + 20 = 30, then add the ones: 5 + 7 = 12, so 30 + 12 = 42.'
            },
            {
                'text': 'What is 8 × 7?',
                'options': ['48', '54', '56', '64'],
                'correct_answer': 2,
                'difficulty': 2,
                'topic': 'Multiplication',
                'explanation': '8 × 7 = 56. This is a basic multiplication fact.'
            },
            {
                'text': 'What is 144 ÷ 12?',
                'options': ['10', '11', '12', '13'],
                'correct_answer': 2,
                'difficulty': 3,
                'topic': 'Division',
                'explanation': '144 ÷ 12 = 12. You can think of this as 12 × 12 = 144.'
            },
            # Medium (4-6)
            {
                'text': 'Solve for x: 2x + 6 = 14',
                'options': ['3', '4', '5', '6'],
                'correct_answer': 1,
                'difficulty': 4,
                'topic': 'Basic Algebra',
                'explanation': 'Subtract 6 from both sides: 2x = 8, then divide by 2: x = 4.'
            },
            {
                'text': 'What is the area of a circle with radius 5?',
                'options': ['25π', '10π', '15π', '20π'],
                'correct_answer': 0,
                'difficulty': 5,
                'topic': 'Geometry',
                'explanation': 'Area = πr² = π(5)² = 25π square units.'
            },
            {
                'text': 'If a shirt costs $40 after a 20% discount, what was the original price?',
                'options': ['$45', '$48', '$50', '$52'],
                'correct_answer': 2,
                'difficulty': 6,
                'topic': 'Percentages',
                'explanation': 'If $40 is 80% of the original price, then original = 40 ÷ 0.8 = $50.'
            },
            # Hard (7-10)
            {
                'text': 'What is the derivative of x² + 3x - 5?',
                'options': ['2x + 3', '2x - 3', 'x² + 3', '2x² + 3'],
                'correct_answer': 0,
                'difficulty': 7,
                'topic': 'Calculus',
                'explanation': 'Using power rule: d/dx(x²) = 2x, d/dx(3x) = 3, d/dx(-5) = 0, so the derivative is 2x + 3.'
            },
            {
                'text': 'What is sin(30°)?',
                'options': ['0', '0.5', '0.866', '1'],
                'correct_answer': 1,
                'difficulty': 8,
                'topic': 'Trigonometry',
                'explanation': 'sin(30°) = 1/2 = 0.5. This is a standard angle in trigonometry.'
            },
            {
                'text': 'Find the limit: lim(x→0) (sin x)/x',
                'options': ['0', '1', '∞', 'undefined'],
                'correct_answer': 1,
                'difficulty': 9,
                'topic': 'Calculus',
                'explanation': 'This is a famous limit in calculus. As x approaches 0, (sin x)/x approaches 1.'
            },
            {
                'text': 'What is the sum of the infinite geometric series 1 + 1/2 + 1/4 + 1/8 + ...?',
                'options': ['1.5', '2', '2.5', '∞'],
                'correct_answer': 1,
                'difficulty': 10,
                'topic': 'Series',
                'explanation': 'For a geometric series with first term a=1 and ratio r=1/2, the sum is a/(1-r) = 1/(1-1/2) = 2.'
            }
        ],
        
        'Physics': [
            # Easy
            {
                'text': 'What is the SI unit of force?',
                'options': ['Joule', 'Newton', 'Watt', 'Pascal'],
                'correct_answer': 1,
                'difficulty': 1,
                'topic': 'Mechanics',
                'explanation': 'The Newton (N) is the SI unit of force, defined as kg⋅m/s².'
            },
            {
                'text': 'What is the acceleration due to gravity on Earth?',
                'options': ['8.8 m/s²', '9.8 m/s²', '10.8 m/s²', '11.8 m/s²'],
                'correct_answer': 1,
                'difficulty': 2,
                'topic': 'Mechanics',
                'explanation': 'The standard acceleration due to gravity on Earth is approximately 9.8 m/s².'
            },
            # Medium
            {
                'text': 'If a car travels at 60 km/h for 2.5 hours, what distance does it cover?',
                'options': ['120 km', '140 km', '150 km', '160 km'],
                'correct_answer': 2,
                'difficulty': 4,
                'topic': 'Kinematics',
                'explanation': 'Distance = Speed × Time = 60 km/h × 2.5 h = 150 km.'
            },
            {
                'text': 'What is the kinetic energy of a 2 kg object moving at 10 m/s?',
                'options': ['20 J', '50 J', '100 J', '200 J'],
                'correct_answer': 2,
                'difficulty': 5,
                'topic': 'Energy',
                'explanation': 'KE = ½mv² = ½(2)(10)² = ½(2)(100) = 100 Joules.'
            },
            # Hard
            {
                'text': 'According to special relativity, what happens to mass as velocity approaches the speed of light?',
                'options': ['Decreases', 'Stays constant', 'Increases', 'Becomes zero'],
                'correct_answer': 2,
                'difficulty': 8,
                'topic': 'Relativity',
                'explanation': 'According to Einstein\'s theory, relativistic mass increases as velocity approaches the speed of light.'
            }
        ],
        
        'Biology': [
            # Easy
            {
                'text': 'What is the basic unit of life?',
                'options': ['Atom', 'Molecule', 'Cell', 'Tissue'],
                'correct_answer': 2,
                'difficulty': 1,
                'topic': 'Cell Biology',
                'explanation': 'The cell is the basic structural and functional unit of all living organisms.'
            },
            {
                'text': 'Which organelle is responsible for photosynthesis?',
                'options': ['Mitochondria', 'Nucleus', 'Chloroplast', 'Ribosome'],
                'correct_answer': 2,
                'difficulty': 2,
                'topic': 'Cell Biology',
                'explanation': 'Chloroplasts contain chlorophyll and are the sites of photosynthesis in plant cells.'
            },
            # Medium
            {
                'text': 'What is the primary function of red blood cells?',
                'options': ['Fight infection', 'Carry oxygen', 'Produce antibodies', 'Store nutrients'],
                'correct_answer': 1,
                'difficulty': 4,
                'topic': 'Human Biology',
                'explanation': 'Red blood cells contain hemoglobin which binds to oxygen and transports it throughout the body.'
            },
            {
                'text': 'In DNA, adenine pairs with which base?',
                'options': ['Guanine', 'Cytosine', 'Thymine', 'Uracil'],
                'correct_answer': 2,
                'difficulty': 5,
                'topic': 'Genetics',
                'explanation': 'In DNA, adenine (A) always pairs with thymine (T), while guanine (G) pairs with cytosine (C).'
            },
            # Hard
            {
                'text': 'Which phase of mitosis involves the separation of sister chromatids?',
                'options': ['Prophase', 'Metaphase', 'Anaphase', 'Telophase'],
                'correct_answer': 2,
                'difficulty': 7,
                'topic': 'Cell Division',
                'explanation': 'During anaphase, sister chromatids separate and move to opposite poles of the cell.'
            }
        ],
        
        'Chemistry': [
            # Easy
            {
                'text': 'What is the chemical formula for water?',
                'options': ['HO', 'H₂O', 'HO₂', 'H₂O₂'],
                'correct_answer': 1,
                'difficulty': 1,
                'topic': 'Basic Chemistry',
                'explanation': 'Water consists of two hydrogen atoms and one oxygen atom: H₂O.'
            },
            {
                'text': 'What is the atomic number of Carbon?',
                'options': ['4', '6', '8', '12'],
                'correct_answer': 1,
                'difficulty': 2,
                'topic': 'Atomic Structure',
                'explanation': 'Carbon has 6 protons, so its atomic number is 6.'
            },
            # Medium
            {
                'text': 'What type of chemical bond involves the sharing of electrons?',
                'options': ['Ionic', 'Covalent', 'Metallic', 'Hydrogen'],
                'correct_answer': 1,
                'difficulty': 4,
                'topic': 'Chemical Bonding',
                'explanation': 'Covalent bonds form when atoms share electrons to achieve stability.'
            },
            {
                'text': 'What is the pH of a neutral solution at 25°C?',
                'options': ['0', '5', '7', '14'],
                'correct_answer': 2,
                'difficulty': 5,
                'topic': 'Acids and Bases',
                'explanation': 'At 25°C, a neutral solution has a pH of 7, with equal H⁺ and OH⁻ concentrations.'
            },
            # Hard
            {
                'text': 'In the periodic table, elements in the same group have the same number of:',
                'options': ['Protons', 'Neutrons', 'Electron shells', 'Valence electrons'],
                'correct_answer': 3,
                'difficulty': 6,
                'topic': 'Periodic Table',
                'explanation': 'Elements in the same group (column) have the same number of valence electrons.'
            }
        ],
        
        'English': [
            # Easy
            {
                'text': 'Which of the following is a noun?',
                'options': ['Running', 'Beautiful', 'Happiness', 'Quickly'],
                'correct_answer': 2,
                'difficulty': 1,
                'topic': 'Grammar - Parts of Speech',
                'explanation': 'Happiness is a noun (abstract noun). Running is a verb, beautiful is an adjective, and quickly is an adverb.'
            },
            {
                'text': 'What is the past tense of "go"?',
                'options': ['Goed', 'Going', 'Went', 'Gone'],
                'correct_answer': 2,
                'difficulty': 2,
                'topic': 'Grammar - Verb Tenses',
                'explanation': 'The past tense of "go" is "went". "Gone" is the past participle.'
            },
            # Medium
            {
                'text': 'Which literary device is used in: "The stars danced in the night sky"?',
                'options': ['Simile', 'Metaphor', 'Personification', 'Alliteration'],
                'correct_answer': 2,
                'difficulty': 4,
                'topic': 'Literary Devices',
                'explanation': 'Personification gives human characteristics to non-human things. Here, stars are said to "dance".'
            },
            {
                'text': 'What is the main theme of Shakespeare\'s "Romeo and Juliet"?',
                'options': ['Revenge', 'Love and fate', 'Power', 'Nature'],
                'correct_answer': 1,
                'difficulty': 5,
                'topic': 'Literature',
                'explanation': 'The main themes of Romeo and Juliet are love and fate, showing how powerful love can be and how fate controls their destiny.'
            },
            # Hard
            {
                'text': 'In poetry, what is "iambic pentameter"?',
                'options': [
                    'Five-line stanza',
                    'Five stressed syllables per line',
                    'Ten syllables with alternating unstressed/stressed pattern',
                    'Rhyme scheme of ABABA'
                ],
                'correct_answer': 2,
                'difficulty': 8,
                'topic': 'Poetry',
                'explanation': 'Iambic pentameter consists of five "feet" of two syllables each (10 total), with an unstressed-stressed pattern.'
            }
        ],
        
        'Social Studies': [
            # Easy
            {
                'text': 'What is the capital of France?',
                'options': ['London', 'Berlin', 'Paris', 'Madrid'],
                'correct_answer': 2,
                'difficulty': 1,
                'topic': 'Geography',
                'explanation': 'Paris is the capital and most populous city of France.'
            },
            {
                'text': 'Who was the first President of the United States?',
                'options': ['Thomas Jefferson', 'George Washington', 'John Adams', 'Benjamin Franklin'],
                'correct_answer': 1,
                'difficulty': 2,
                'topic': 'History',
                'explanation': 'George Washington served as the first President from 1789 to 1797.'
            },
            # Medium
            {
                'text': 'Which ancient civilization built Machu Picchu?',
                'options': ['Maya', 'Aztec', 'Inca', 'Olmec'],
                'correct_answer': 2,
                'difficulty': 4,
                'topic': 'History',
                'explanation': 'Machu Picchu was built by the Inca civilization in Peru around 1450 CE.'
            },
            {
                'text': 'What economic system is characterized by private ownership and free markets?',
                'options': ['Socialism', 'Communism', 'Capitalism', 'Feudalism'],
                'correct_answer': 2,
                'difficulty': 5,
                'topic': 'Economics',
                'explanation': 'Capitalism is based on private ownership of means of production and free market principles.'
            },
            # Hard
            {
                'text': 'The Treaty of Versailles ended which war?',
                'options': ['Napoleonic Wars', 'World War I', 'World War II', 'Franco-Prussian War'],
                'correct_answer': 1,
                'difficulty': 6,
                'topic': 'History',
                'explanation': 'The Treaty of Versailles was signed in 1919, officially ending World War I.'
            }
        ]
    }
    
    # Additional questions to ensure variety at each difficulty level
    additional_math_questions = [
        {
            'text': 'What is 234 + 567?',
            'options': ['791', '801', '811', '821'],
            'correct_answer': 1,
            'difficulty': 2,
            'topic': 'Addition',
            'explanation': '234 + 567 = 801. Add hundreds: 200+500=700, tens: 30+60=90, ones: 4+7=11. Total: 700+90+11=801.'
        },
        {
            'text': 'If 5x - 3 = 22, what is x?',
            'options': ['3', '4', '5', '6'],
            'correct_answer': 2,
            'difficulty': 5,
            'topic': 'Algebra',
            'explanation': 'Add 3 to both sides: 5x = 25. Divide by 5: x = 5.'
        },
        {
            'text': 'What is the volume of a cube with side length 4?',
            'options': ['16', '32', '48', '64'],
            'correct_answer': 3,
            'difficulty': 4,
            'topic': 'Geometry',
            'explanation': 'Volume of a cube = side³ = 4³ = 64 cubic units.'
        },
        {
            'text': 'What is 3/4 + 2/3?',
            'options': ['5/7', '5/12', '17/12', '7/12'],
            'correct_answer': 2,
            'difficulty': 6,
            'topic': 'Fractions',
            'explanation': 'Find common denominator: 3/4 = 9/12, 2/3 = 8/12. So 9/12 + 8/12 = 17/12.'
        }
    ]
    
    additional_science_questions = [
        {
            'text': 'What planet is known as the Red Planet?',
            'options': ['Venus', 'Mars', 'Jupiter', 'Saturn'],
            'correct_answer': 1,
            'difficulty': 2,
            'topic': 'Astronomy',
            'subject': 'Physics',
            'explanation': 'Mars is called the Red Planet due to iron oxide (rust) on its surface.'
        },
        {
            'text': 'What is the powerhouse of the cell?',
            'options': ['Nucleus', 'Ribosome', 'Mitochondria', 'Golgi body'],
            'correct_answer': 2,
            'difficulty': 3,
            'topic': 'Cell Biology',
            'subject': 'Biology',
            'explanation': 'Mitochondria produce ATP through cellular respiration, providing energy for the cell.'
        },
        {
            'text': 'Which gas makes up about 78% of Earth\'s atmosphere?',
            'options': ['Oxygen', 'Carbon dioxide', 'Nitrogen', 'Argon'],
            'correct_answer': 2,
            'difficulty': 4,
            'topic': 'Earth Science',
            'subject': 'Chemistry',
            'explanation': 'Nitrogen comprises about 78% of Earth\'s atmosphere, with oxygen at about 21%.'
        }
    ]
    
    # Insert all predefined questions
    total_questions = 0
    
    # Insert main subject questions
    for subject, questions in subjects_questions.items():
        print(f"\nInserting questions for {subject}...")
        for q_data in questions:
            question = Question(
                text=q_data['text'],
                options=q_data['options'],
                correct_answer=q_data['correct_answer'],
                difficulty=q_data['difficulty'],
                topic=q_data['topic'],
                subject=subject
            )
            q_dict = question.to_dict()
            q_dict['explanation'] = q_data.get('explanation', '')
            q_dict['is_sample'] = False
            db.questions.insert_one(q_dict)
            total_questions += 1
    
    # Insert additional math questions
    print("\nInserting additional mathematics questions...")
    for q_data in additional_math_questions:
        question = Question(
            text=q_data['text'],
            options=q_data['options'],
            correct_answer=q_data['correct_answer'],
            difficulty=q_data['difficulty'],
            topic=q_data['topic'],
            subject='Mathematics'
        )
        q_dict = question.to_dict()
        q_dict['explanation'] = q_data.get('explanation', '')
        q_dict['is_sample'] = False
        db.questions.insert_one(q_dict)
        total_questions += 1
    
    # Insert additional science questions
    print("\nInserting additional science questions...")
    for q_data in additional_science_questions:
        question = Question(
            text=q_data['text'],
            options=q_data['options'],
            correct_answer=q_data['correct_answer'],
            difficulty=q_data['difficulty'],
            topic=q_data['topic'],
            subject=q_data['subject']
        )
        q_dict = question.to_dict()
        q_dict['explanation'] = q_data.get('explanation', '')
        q_dict['is_sample'] = False
        db.questions.insert_one(q_dict)
        total_questions += 1
    
    # Add a few template questions for each subject at various difficulty levels
    # These will be marked as samples and should be replaced by AI-generated questions
    print("\nAdding minimal sample questions for coverage...")
    for subject in subjects_questions.keys():
        for difficulty in [3, 6, 9]:  # Only add a few difficulties
            question = Question(
                text=f'Sample {subject} question (Difficulty {difficulty})',
                options=['Option A', 'Option B', 'Option C', 'Option D'],
                correct_answer=random.randint(0, 3),
                difficulty=difficulty,
                topic=f'{subject} General',
                subject=subject
            )
            q_dict = question.to_dict()
            q_dict['is_sample'] = True  # Mark as sample
            q_dict['explanation'] = 'This is a sample question. Real questions will be generated based on your performance.'
            db.questions.insert_one(q_dict)
            total_questions += 1
    
    print(f"\n{'='*50}")
    print(f"Database seeded successfully!")
    print(f"Created {len(users_data)} users")
    print(f"Created {total_questions} questions:")
    
    # Count questions by subject and difficulty
    for subject in subjects_questions.keys():
        count = db.questions.count_documents({'subject': subject, 'is_sample': {'$ne': True}})
        sample_count = db.questions.count_documents({'subject': subject, 'is_sample': True})
        print(f"  - {subject}: {count} real questions, {sample_count} sample questions")
    
    print(f"\nTotal questions in database: {db.questions.count_documents({})}")
    print("\nYou can login with:")
    print("  Teacher: teacher@example.com / teacher123")
    print("  Student: student1@example.com / student123")
    print("\nNote: Make sure to set your OpenAI API key in .env for dynamic question generation!")
    print("Without API key, you'll get template-based questions.")
    print(f"{'='*50}")

if __name__ == '__main__':
    seed_database()