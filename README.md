# AI-Driven Adaptive Assessment System

An intelligent assessment platform that dynamically adjusts question difficulty based on student performance in real-time.

## Features

- **Adaptive Testing**: Questions automatically adjust difficulty based on student responses
- **Real-time Analytics**: Comprehensive performance tracking and learning gap identification
- **Teacher Dashboard**: Monitor student progress and manage question bank
- **Student Dashboard**: Track personal progress and performance metrics
- **ML-Powered**: Uses machine learning to optimize the assessment experience

## Prerequisites

- Python 3.8+ (for backend)
- Node.js 14+ (for frontend)
- MongoDB 4.4+
- macOS M1 compatible

## Installation

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
Create a virtual environment:
bash
python3 -m venv venv
source venv/bin/activate
Install dependencies:
bash
pip install -r requirements.txt
Create a .env file in the backend directory:
env
SECRET_KEY=your-secret-key-here
MONGO_URI=mongodb://localhost:27017/adaptive_assessment
JWT_SECRET_KEY=your-jwt-secret-here
Start MongoDB:
bash
brew services start mongodb-community
Seed the database:
bash
python seed_data.py
Run the backend server:
bash
python app.py
The backend will run on http://localhost:5000

Frontend Setup
Navigate to the frontend directory:
bash
cd frontend
Install dependencies:
bash
npm install
Start the development server:
bash
npm start
The frontend will run on http://localhost:3000

