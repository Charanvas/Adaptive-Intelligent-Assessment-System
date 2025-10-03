import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Button,
  LinearProgress,
  Chip,
  Fade,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Paper,
  Divider,
  CircularProgress
} from '@mui/material';
import {
  CheckCircle,
  Cancel,
  Timer as TimerIcon,
  Lightbulb,
  NavigateNext,
  Psychology,
  EmojiEvents,
  Image as ImageIcon
} from '@mui/icons-material';
import { motion, AnimatePresence } from 'framer-motion';
import { toast } from 'react-toastify';
import Confetti from 'react-confetti';
import { assessmentService } from '../services/assessment';
import QuestionDisplay from './QuestionDisplay';
import EssayGrading from './EssayGrading';
import api from '../services/api';

const MotionCard = motion(Card);

const Assessment = () => {
  const { assessmentId } = useParams();
  const navigate = useNavigate();
  const [currentQuestion, setCurrentQuestion] = useState(null);
  const [selectedAnswer, setSelectedAnswer] = useState(null);
  const [questionNumber, setQuestionNumber] = useState(1);
  const [totalQuestions, setTotalQuestions] = useState(10);
  const [loading, setLoading] = useState(false);
  const [startTime, setStartTime] = useState(Date.now());
  const [elapsedTime, setElapsedTime] = useState(0);
  const [showExplanation, setShowExplanation] = useState(false);
  const [lastAnswerCorrect, setLastAnswerCorrect] = useState(null);
  const [explanation, setExplanation] = useState('');
  const [showConfetti, setShowConfetti] = useState(false);
  const [currentDifficulty, setCurrentDifficulty] = useState(5);
  const [isEssayQuestion, setIsEssayQuestion] = useState(false);
  const [essayGrading, setEssayGrading] = useState(null);
  const [gradingLoading, setGradingLoading] = useState(false);

  useEffect(() => {
    const assessmentData = sessionStorage.getItem('currentAssessment');
    if (assessmentData) {
      const data = JSON.parse(assessmentData);
      setCurrentQuestion(data.currentQuestion);
      setQuestionNumber(data.questionNumber);
      setTotalQuestions(data.totalQuestions);
      setCurrentDifficulty(data.currentQuestion.difficulty || 5);
    } else {
      navigate('/dashboard');
    }
  }, [navigate]);

  useEffect(() => {
    const timer = setInterval(() => {
      setElapsedTime(Math.floor((Date.now() - startTime) / 1000));
    }, 1000);

    return () => clearInterval(timer);
  }, [startTime]);

  useEffect(() => {
    if (currentQuestion) {
      setIsEssayQuestion(currentQuestion.type === 'essay');
    }
  }, [currentQuestion]);

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  const getDifficultyColor = (difficulty) => {
    if (difficulty <= 3) return '#4caf50';
    if (difficulty <= 7) return '#ff9800';
    return '#f44336';
  };

  const getDifficultyLabel = (difficulty) => {
    if (difficulty <= 3) return 'Easy';
    if (difficulty <= 7) return 'Medium';
    return 'Hard';
  };

  const handleSubmitAnswer = async () => {
    if (isEssayQuestion && (!selectedAnswer || selectedAnswer.trim().length < 50)) {
      toast.warning('Please write a more detailed answer (at least 50 characters)');
      return;
    } else if (!isEssayQuestion && selectedAnswer === null) {
      toast.warning('Please select an answer');
      return;
    }

    setLoading(true);
    const timeTaken = elapsedTime;

    try {
      // For essay questions, grade first
      if (isEssayQuestion) {
        setGradingLoading(true);
        const gradingResponse = await api.post('/advanced/grade-essay', {
          question: currentQuestion.text,
          answer: selectedAnswer,
          key_concepts: currentQuestion.key_concepts || [],
          reference_answer: currentQuestion.reference_answer || null
        });
        
        setEssayGrading(gradingResponse.data);
        setGradingLoading(false);
        
        // Use the essay score for assessment
        const isCorrect = gradingResponse.data.percentage >= 60; // 60% pass threshold
        
        // Submit to regular assessment flow
        const response = await assessmentService.submitAnswer({
          assessment_id: assessmentId,
          question_id: currentQuestion.id,
          answer: selectedAnswer,
          time_taken: timeTaken,
          is_essay: true,
          essay_score: gradingResponse.data.percentage
        });
        
        handleSubmissionResponse(response, isCorrect);
      } else {
        // Regular multiple choice submission
        const response = await assessmentService.submitAnswer({
          assessment_id: assessmentId,
          question_id: currentQuestion.id,
          answer: selectedAnswer,
          time_taken: timeTaken
        });

        handleSubmissionResponse(response, response.data.last_answer_correct);
      }
    } catch (error) {
      console.error('Error submitting answer:', error);
      toast.error('Failed to submit answer. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmissionResponse = (response, isCorrect) => {
    setLastAnswerCorrect(isCorrect);
    setExplanation(response.data.explanation || '');
    
    if (isCorrect) {
      toast.success('Correct! Well done! 🎉');
    } else {
      toast.error('Incorrect. Keep trying! 💪');
    }

    if (response.data.completed) {
      setShowConfetti(true);
      setShowExplanation(true);
      
      setTimeout(() => {
        toast.success(`Assessment completed! Your score: ${response.data.score}/${response.data.total}`);
        sessionStorage.removeItem('currentAssessment');
        navigate('/dashboard');
      }, 3000);
    } else {
      setShowExplanation(true);
      setCurrentDifficulty(response.data.current_difficulty);
      
      setTimeout(() => {
        setCurrentQuestion(response.data.question);
        setQuestionNumber(response.data.question.question_number);
        setSelectedAnswer(null);
        setStartTime(Date.now());
        setElapsedTime(0);
        setShowExplanation(false);
        setLastAnswerCorrect(null);
        setEssayGrading(null);
        
        sessionStorage.setItem('currentAssessment', JSON.stringify({
          assessmentId,
          currentQuestion: response.data.question,
          questionNumber: response.data.question.question_number,
          totalQuestions,
          startTime: Date.now()
        }));
      }, 2000);
    }
  };

  if (!currentQuestion) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: '60vh' }}>
        <Typography>Loading...</Typography>
      </Box>
    );
  }

  return (
    <Box sx={{ maxWidth: 900, mx: 'auto', p: 3 }}>
      {showConfetti && <Confetti />}
      
      {/* Progress Header */}
      <Card sx={{ mb: 3, background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' }}>
        <CardContent>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
            <Typography variant="h6" sx={{ color: 'white' }}>
              Question {questionNumber} of {totalQuestions}
            </Typography>
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
              <Chip
                icon={<Psychology />}
                label={`${getDifficultyLabel(currentDifficulty)} (${currentDifficulty}/10)`}
                sx={{ 
                  bgcolor: 'white', 
                  color: getDifficultyColor(currentDifficulty),
                  fontWeight: 600
                }}
              />
              <Chip
                icon={<TimerIcon />}
                label={formatTime(elapsedTime)}
                sx={{ bgcolor: 'white', color: '#333' }}
              />
            </Box>
          </Box>
          <LinearProgress
            variant="determinate"
            value={(questionNumber / totalQuestions) * 100}
            sx={{
              height: 8,
              borderRadius: 4,
              bgcolor: 'rgba(255, 255, 255, 0.3)',
              '& .MuiLinearProgress-bar': {
                borderRadius: 4,
                bgcolor: 'white'
              }
            }}
          />
        </CardContent>
      </Card>

      {/* Main Question Card */}
      <AnimatePresence mode="wait">
        <MotionCard
          key={currentQuestion.id}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: -20 }}
          transition={{ duration: 0.3 }}
          sx={{ mb: 3 }}
        >
          <CardContent sx={{ p: 4 }}>
            {currentQuestion.topic && (
              <Box sx={{ display: 'flex', gap: 1, mb: 2 }}>
                <Chip
                  label={currentQuestion.topic}
                  size="small"
                  sx={{ bgcolor: '#e3f2fd', color: '#1976d2' }}
                />
                {currentQuestion.type === 'multimodal' && (
                  <Chip
                    label="Visual Question"
                    size="small"
                    icon={<ImageIcon />}
                    sx={{ bgcolor: '#f3e5f5', color: '#7b1fa2' }}
                  />
                )}
                {currentQuestion.subjects_integrated && (
                  <Chip
                    label={`Cross-Subject: ${currentQuestion.subjects_integrated.join(' + ')}`}
                    size="small"
                    sx={{ bgcolor: '#e8f5e9', color: '#2e7d32' }}
                  />
                )}
              </Box>
            )}
            
            <QuestionDisplay
              question={currentQuestion}
              selectedAnswer={selectedAnswer}
              onSelectAnswer={setSelectedAnswer}
              showResult={showExplanation}
              isCorrect={lastAnswerCorrect}
            />

            {/* Essay Grading Results */}
            {isEssayQuestion && essayGrading && showExplanation && (
              <Box sx={{ mt: 3 }}>
                <Divider sx={{ mb: 3 }} />
                <Typography variant="h6" gutterBottom>
                  Essay Grading Results
                </Typography>
                <EssayGrading 
                  gradingReport={essayGrading} 
                  loading={gradingLoading}
                />
              </Box>
            )}

            {/* Regular explanation for multiple choice */}
            {!isEssayQuestion && showExplanation && explanation && (
              <Fade in>
                <Paper
                  sx={{
                    mt: 3,
                    p: 2,
                    bgcolor: lastAnswerCorrect ? '#e8f5e9' : '#ffebee',
                    borderLeft: `4px solid ${lastAnswerCorrect ? '#4caf50' : '#f44336'}`
                  }}
                >
                  <Box sx={{ display: 'flex', alignItems: 'flex-start' }}>
                    <Lightbulb sx={{ mr: 1, color: lastAnswerCorrect ? '#4caf50' : '#f44336' }} />
                    <Box>
                      <Typography variant="subtitle2" gutterBottom sx={{ fontWeight: 600 }}>
                        Explanation
                      </Typography>
                      <Typography variant="body2">
                        {explanation}
                      </Typography>
                    </Box>
                  </Box>
                </Paper>
              </Fade>
            )}
          </CardContent>
        </MotionCard>
      </AnimatePresence>

      {/* Action Buttons */}
      <Box sx={{ textAlign: 'center' }}>
        {!showExplanation ? (
          <Button
            variant="contained"
            size="large"
            onClick={handleSubmitAnswer}
            disabled={loading || (isEssayQuestion ? !selectedAnswer?.trim() : selectedAnswer === null)}
            startIcon={loading ? <CircularProgress size={20} /> : <NavigateNext />}
            sx={{
              px: 4,
              py: 1.5,
              background: 'linear-gradient(45deg, #667eea 30%, #764ba2 90%)',
              '&:hover': {
                background: 'linear-gradient(45deg, #764ba2 30%, #667eea 90%)',
              },
              '&:disabled': {
                background: '#ccc'
              }
            }}
          >
            {loading ? 'Submitting...' : 'Submit Answer'}
          </Button>
        ) : (
          <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 1 }}>
            {lastAnswerCorrect ? (
              <CheckCircle sx={{ color: '#4caf50', fontSize: 40 }} />
            ) : (
              <Cancel sx={{ color: '#f44336', fontSize: 40 }} />
            )}
            <Typography variant="h6" sx={{ color: lastAnswerCorrect ? '#4caf50' : '#f44336' }}>
              {lastAnswerCorrect ? 'Correct!' : 'Incorrect'}
            </Typography>
          </Box>
        )}
      </Box>

      {/* Explanation Dialog for completion */}
      <Dialog
        open={showExplanation && showConfetti}
        onClose={() => navigate('/dashboard')}
        maxWidth="sm"
        fullWidth
      >
        <DialogTitle sx={{ textAlign: 'center', pt: 3 }}>
          <EmojiEvents sx={{ fontSize: 60, color: '#ffd700' }} />
          <Typography variant="h5" sx={{ mt: 2 }}>
            Assessment Completed!
          </Typography>
        </DialogTitle>
        <DialogContent>
          <Typography variant="body1" textAlign="center">
            Great job completing the assessment! Your results have been saved and you can view detailed analytics in your dashboard.
          </Typography>
        </DialogContent>
        <DialogActions sx={{ justifyContent: 'center', pb: 3 }}>
          <Button
            variant="contained"
            onClick={() => navigate('/dashboard')}
            sx={{ px: 4 }}
          >
            Back to Dashboard
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default Assessment;