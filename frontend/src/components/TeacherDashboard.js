import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Button,
  Grid,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Chip,
  ToggleButton,
  ToggleButtonGroup,
  Tooltip,
  Switch,
  FormControlLabel
} from '@mui/material';
import {
  Dashboard,
  Assessment,
  Analytics,
  Add,
  School,
  Psychology,
  TrendingUp,
  Image as ImageIcon
} from '@mui/icons-material';
import { toast } from 'react-toastify';
import api from '../services/api';
import { advancedAssessmentService } from '../services/advancedAssessment';

const TeacherDashboard = () => {
  const [students, setStudents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showAddQuestion, setShowAddQuestion] = useState(false);
  const [questionForm, setQuestionForm] = useState({
    text: '',
    options: ['', '', '', ''],
    correct_answer: 0,
    difficulty: 5,
    topic: '',
    subject: 'Mathematics',
    type: 'multiple_choice',
    reference_answer: '',
    key_concepts: [],
    explanation: ''
  });
  
  // New states for advanced features
  const [questionType, setQuestionType] = useState('multiple_choice');
  const [includeVisual, setIncludeVisual] = useState(false);
  const [crossSubjectEnabled, setCrossSubjectEnabled] = useState(false);
  const [selectedSubjects, setSelectedSubjects] = useState([]);
  
  const navigate = useNavigate();

  useEffect(() => {
    fetchTeacherOverview();
  }, []);

  const fetchTeacherOverview = async () => {
    try {
      const response = await api.get('/analytics/teacher/overview');
      setStudents(response.data);
    } catch (error) {
      console.error('Error fetching teacher overview:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleQuestionFormChange = (e) => {
    const { name, value } = e.target;
    setQuestionForm(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleOptionChange = (index, value) => {
    const newOptions = [...questionForm.options];
    newOptions[index] = value;
    setQuestionForm(prev => ({
      ...prev,
      options: newOptions
    }));
  };

  const handleAddQuestion = async (e) => {
    e.preventDefault();
    
    try {
      const questionData = {
        ...questionForm,
        correct_answer: parseInt(questionForm.correct_answer),
        difficulty: parseInt(questionForm.difficulty),
        type: questionType
      };
      
      await api.post('/questions/add', questionData);
      
      toast.success('Question added successfully!');
      setShowAddQuestion(false);
      setQuestionForm({
        text: '',
        options: ['', '', '', ''],
        correct_answer: 0,
        difficulty: 5,
        topic: '',
        subject: 'Mathematics',
        type: 'multiple_choice',
        reference_answer: '',
        key_concepts: [],
        explanation: ''
      });
    } catch (error) {
      console.error('Error adding question:', error);
      toast.error('Failed to add question. Please try again.');
    }
  };

  const viewStudentAnalytics = (studentId) => {
    navigate(`/analytics?studentId=${studentId}`);
  };

  if (loading) {
    return (
      <div className="loading">
        <div className="spinner"></div>
        <p>Loading teacher dashboard...</p>
      </div>
    );
  }

  return (
    <div>
      <h1>Teacher Dashboard</h1>
      
      <div className="dashboard-grid">
        <div className="stat-card">
          <h3>{students.length}</h3>
          <p>Total Students</p>
        </div>
        
        <div className="stat-card">
          <h3>{students.reduce((sum, s) => sum + s.total_assessments, 0)}</h3>
          <p>Total Assessments</p>
        </div>
        
        <div className="stat-card">
          <h3>
            {students.length > 0 
              ? (students.reduce((sum, s) => sum + s.average_score, 0) / students.length).toFixed(1)
              : 0}
          </h3>
          <p>Class Average</p>
        </div>
      </div>
      
      <div className="card" style={{ marginTop: '30px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <h2>Question Bank</h2>
          <button 
            className="btn" 
            onClick={() => setShowAddQuestion(!showAddQuestion)}
          >
            {showAddQuestion ? 'Cancel' : 'Add Question'}
          </button>
        </div>
        
        {showAddQuestion && (
          <form onSubmit={handleAddQuestion} style={{ marginTop: '20px' }}>
            {/* Question Type Selection */}
            <Box sx={{ mb: 3 }}>
              <Typography variant="subtitle2" gutterBottom>
                Question Type
              </Typography>
              <ToggleButtonGroup
                value={questionType}
                exclusive
                onChange={(e, value) => {
                  if (value) {
                    setQuestionType(value);
                    setQuestionForm(prev => ({ ...prev, type: value }));
                  }
                }}
                sx={{ mb: 2 }}
              >
                <ToggleButton value="multiple_choice">
                  <Tooltip title="Traditional Multiple Choice">
                    <span>Multiple Choice</span>
                  </Tooltip>
                </ToggleButton>
                <ToggleButton value="essay">
                  <Tooltip title="Essay Question with AI Grading">
                    <span>Essay</span>
                  </Tooltip>
                </ToggleButton>
                <ToggleButton value="multimodal">
                  <Tooltip title="Question with Visual Elements">
                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
                      <ImageIcon fontSize="small" />
                      <span>Visual</span>
                    </Box>
                  </Tooltip>
                </ToggleButton>
              </ToggleButtonGroup>
            </Box>

            {/* Subject Selection */}
            <div className="form-group">
              <label>Subject</label>
              <select
                name="subject"
                value={questionForm.subject}
                onChange={handleQuestionFormChange}
                required
              >
                <option value="Mathematics">Mathematics</option>
                <option value="Physics">Physics</option>
                <option value="Biology">Biology</option>
                <option value="Chemistry">Chemistry</option>
                <option value="English">English</option>
                <option value="Social Studies">Social Studies</option>
              </select>
            </div>

            {/* Advanced Options */}
            <Box sx={{ mb: 3, p: 2, bgcolor: 'background.default', borderRadius: 1 }}>
              <Typography variant="subtitle2" gutterBottom>
                Advanced Options
              </Typography>
              
              <FormControlLabel
                control={
                  <Switch
                    checked={crossSubjectEnabled}
                    onChange={(e) => setCrossSubjectEnabled(e.target.checked)}
                  />
                }
                label="Cross-Subject Integration"
              />
              
              {questionType === 'multimodal' && (
                <FormControlLabel
                  control={
                    <Switch
                      checked={includeVisual}
                      onChange={(e) => setIncludeVisual(e.target.checked)}
                    />
                  }
                  label="Include Visual Element"
                />
              )}
            </Box>

            {/* Cross-Subject Selection */}
            {crossSubjectEnabled && (
              <Box sx={{ mb: 2 }}>
                <Typography variant="subtitle2" gutterBottom>
                  Select Subjects to Integrate
                </Typography>
                <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1 }}>
                  {['Mathematics', 'Physics', 'Chemistry', 'Biology'].map(subject => (
                    <Chip
                      key={subject}
                      label={subject}
                      onClick={() => {
                        setSelectedSubjects(prev =>
                          prev.includes(subject)
                            ? prev.filter(s => s !== subject)
                            : [...prev, subject]
                        );
                      }}
                      color={selectedSubjects.includes(subject) ? 'primary' : 'default'}
                      variant={selectedSubjects.includes(subject) ? 'filled' : 'outlined'}
                    />
                  ))}
                </Box>
              </Box>
            )}

            {/* Topic */}
            <div className="form-group">
              <label>Topic</label>
              <input
                type="text"
                name="topic"
                value={questionForm.topic}
                onChange={handleQuestionFormChange}
                required
                placeholder="Enter topic (e.g., Algebra, Mechanics, Cell Biology)"
              />
            </div>

            {/* Difficulty */}
            <div className="form-group">
              <label>Difficulty (1-10)</label>
              <input
                type="number"
                name="difficulty"
                value={questionForm.difficulty}
                onChange={handleQuestionFormChange}
                min="1"
                max="10"
                required
              />
            </div>

            {/* AI Generation Button - Available for all types */}
            <Box sx={{ mb: 3 }}>
              <Button
                variant="contained"
                color="secondary"
                fullWidth
                onClick={async () => {
                  try {
                    let response;
                    
                    // Show loading
                    toast.info('Generating question with AI...');
                    
                    if (crossSubjectEnabled && selectedSubjects.length >= 2) {
                      // Cross-subject question
                      response = await advancedAssessmentService.generateCrossSubjectQuestion(
                        selectedSubjects,
                        questionForm.difficulty
                      );
                    } else if (questionType === 'multimodal') {
                      // Multimodal question
                      response = await advancedAssessmentService.generateMultimodalQuestion({
                        subject: questionForm.subject,
                        topic: questionForm.topic,
                        difficulty: questionForm.difficulty,
                        include_visual: includeVisual
                      });
                    } else if (questionType === 'essay') {
                      // Essay question
                      response = await api.post('/advanced/generate-essay-question', {
                        subject: questionForm.subject,
                        topic: questionForm.topic,
                        difficulty: questionForm.difficulty
                      });
                    } else {
                      // Regular MCQ
                      response = await api.post('/advanced/generate-mcq', {
                        subject: questionForm.subject,
                        topic: questionForm.topic,
                        difficulty: questionForm.difficulty
                      });
                    }
                    
                    if (response?.data) {
                      toast.success('Question generated successfully!');
                      
                      // Populate form with generated question
                      setQuestionForm(prev => ({
                        ...prev,
                        text: response.data.text,
                        options: response.data.options || prev.options,
                        correct_answer: response.data.correct_answer !== undefined ? response.data.correct_answer : prev.correct_answer,
                        type: response.data.type || questionType,
                        visual: response.data.visual,
                        reference_answer: response.data.reference_answer || prev.reference_answer,
                        key_concepts: response.data.key_concepts || prev.key_concepts,
                        explanation: response.data.explanation || ''
                      }));
                    }
                  } catch (error) {
                    console.error('Error generating question:', error);
                    toast.error(`Failed to generate question: ${error.response?.data?.error || error.message}`);
                  }
                }}
                startIcon={<Psychology />}
              >
                Generate Question with AI
              </Button>
            </Box>

            {/* Question Text */}
            <div className="form-group">
              <label>Question Text</label>
              <textarea
                name="text"
                value={questionForm.text}
                onChange={handleQuestionFormChange}
                required
                placeholder={
                  questionType === 'essay' 
                    ? "Enter an essay question or let AI generate one..."
                    : "Enter your question or let AI generate one..."
                }
                rows={3}
                style={{ width: '100%', padding: '8px' }}
              />
            </div>
            
            {/* Options for multiple choice */}
            {questionType !== 'essay' && (
              <>
                <div className="form-group">
                  <label>Options</label>
                  {questionForm.options.map((option, index) => (
                    <input
                      key={index}
                      type="text"
                      value={option}
                      onChange={(e) => handleOptionChange(index, e.target.value)}
                      placeholder={`Option ${index + 1}`}
                      required
                      style={{ marginBottom: '10px' }}
                    />
                  ))}
                </div>
                
                <div className="form-group">
                  <label>Correct Answer</label>
                  <select
                    name="correct_answer"
                    value={questionForm.correct_answer}
                    onChange={handleQuestionFormChange}
                    required
                  >
                    <option value={0}>Option 1</option>
                    <option value={1}>Option 2</option>
                    <option value={2}>Option 3</option>
                    <option value={3}>Option 4</option>
                  </select>
                </div>
              </>
            )}
            
            {/* Essay-specific fields */}
            {questionType === 'essay' && (
              <>
                <div className="form-group">
                  <label>Reference Answer (Optional)</label>
                  <textarea
                    name="reference_answer"
                    value={questionForm.reference_answer || ''}
                    onChange={handleQuestionFormChange}
                    placeholder="Provide a model answer for grading reference..."
                    rows={4}
                    style={{ width: '100%', padding: '8px' }}
                  />
                </div>
                
                <div className="form-group">
                  <label>Key Concepts (comma-separated)</label>
                  <input
                    type="text"
                    name="key_concepts"
                    value={questionForm.key_concepts?.join(', ') || ''}
                    onChange={(e) => {
                      const concepts = e.target.value.split(',').map(c => c.trim()).filter(c => c);
                      setQuestionForm(prev => ({ ...prev, key_concepts: concepts }));
                    }}
                    placeholder="concept1, concept2, concept3"
                  />
                </div>
              </>
            )}
            
            {/* Explanation field */}
            <div className="form-group">
              <label>Explanation (Optional)</label>
              <textarea
                name="explanation"
                value={questionForm.explanation || ''}
                onChange={handleQuestionFormChange}
                placeholder="Explain why this is the correct answer..."
                rows={2}
                style={{ width: '100%', padding: '8px' }}
              />
            </div>
            
            <Box sx={{ display: 'flex', gap: 2, mt: 3 }}>
              <Button 
                type="submit" 
                variant="contained"
                disabled={!questionForm.text.trim()}
              >
                Save Question
              </Button>
              
              <Button
                variant="outlined"
                onClick={() => {
                  setShowAddQuestion(false);
                  setQuestionForm({
                    text: '',
                    options: ['', '', '', ''],
                    correct_answer: 0,
                    difficulty: 5,
                    topic: '',
                    subject: 'Mathematics',
                    type: 'multiple_choice',
                    reference_answer: '',
                    key_concepts: [],
                    explanation: ''
                  });
                }}
              >
                Cancel
              </Button>
            </Box>
          </form>
        )}
      </div>
      
      <div className="card">
        <h2>Student Performance</h2>
        {students.length === 0 ? (
          <p>No student data available yet.</p>
        ) : (
          <table style={{ width: '100%', borderCollapse: 'collapse' }}>
            <thead>
              <tr style={{ borderBottom: '2px solid #ddd' }}>
                <th style={{ padding: '10px', textAlign: 'left' }}>Student Name</th>
                <th style={{ padding: '10px', textAlign: 'left' }}>Assessments</th>
                <th style={{ padding: '10px', textAlign: 'left' }}>Average Score</th>
                <th style={{ padding: '10px', textAlign: 'left' }}>Actions</th>
              </tr>
            </thead>
            <tbody>
              {students.map((student) => (
                <tr key={student.student_id} style={{ borderBottom: '1px solid #eee' }}>
                  <td style={{ padding: '10px' }}>{student.student_name}</td>
                  <td style={{ padding: '10px' }}>{student.total_assessments}</td>
                  <td style={{ padding: '10px' }}>{student.average_score.toFixed(1)}</td>
                  <td style={{ padding: '10px' }}>
                    <button
                      className="btn btn-secondary"
                      onClick={() => viewStudentAnalytics(student.student_id)}
                      style={{ fontSize: '14px', padding: '5px 10px' }}
                    >
                      View Analytics
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
};

export default TeacherDashboard;