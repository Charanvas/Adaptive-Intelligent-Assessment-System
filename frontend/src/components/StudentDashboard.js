import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Button,
  Grid,
  LinearProgress,
  Chip,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Skeleton,
  Zoom,
  Fade,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  FormControl,
  InputLabel,
  Select,
  MenuItem
} from '@mui/material';
import {
  Assessment as AssessmentIcon,
  TrendingUp,
  School,
  PlayArrowRounded,
  EmojiEvents,
  LocalFireDepartment,
  Analytics as AnalyticsIcon
} from '@mui/icons-material';
import { motion } from 'framer-motion';
import { toast } from 'react-toastify';
import { assessmentService } from '../services/assessment';
import { useAuth } from '../context/AuthContext';
import { getSocket } from '../services/socket';

const MotionCard = motion(Card);

const StudentDashboard = () => {
  const [assessments, setAssessments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [startingAssessment, setStartingAssessment] = useState(false);
  const [liveStats, setLiveStats] = useState({
    total_assessments: 0,
    completed_assessments: 0,
    average_score: 0,
    recent_score: 0
  });
  const [openSubjectDialog, setOpenSubjectDialog] = useState(false);
  const [selectedSubject, setSelectedSubject] = useState('Mathematics');
  
  const navigate = useNavigate();
  const { user } = useAuth();

  useEffect(() => {
    fetchAssessmentHistory();
    fetchLiveStats();
    
    // Set up socket listeners for real-time updates
    const socket = getSocket();
    if (socket) {
      socket.on('assessment_completed', (data) => {
        if (data.student_id === user.id) {
          fetchAssessmentHistory();
          fetchLiveStats();
          toast.success(`Assessment completed! Score: ${data.score}/${data.total}`);
        }
      });
    }

    // Refresh stats every 30 seconds
    const interval = setInterval(fetchLiveStats, 30000);

    return () => {
      clearInterval(interval);
    };
  }, [user.id]);

  const fetchAssessmentHistory = async () => {
    try {
      const response = await assessmentService.getHistory();
      setAssessments(response.data);
    } catch (error) {
      console.error('Error fetching assessments:', error);
      toast.error('Failed to load assessment history');
    } finally {
      setLoading(false);
    }
  };

  const fetchLiveStats = async () => {
    try {
      const response = await assessmentService.getLiveStats();
      setLiveStats(response.data);
    } catch (error) {
      console.error('Error fetching live stats:', error);
    }
  };

  const startNewAssessment = async () => {
    setOpenSubjectDialog(true);
  };

  const handleStartAssessment = async () => {
    setOpenSubjectDialog(false);
    setStartingAssessment(true);
    
    try {
      const response = await assessmentService.startAssessment({
        subject: selectedSubject,
        total_questions: 10
      });
      
      sessionStorage.setItem('currentAssessment', JSON.stringify({
        assessmentId: response.data.assessment_id,
        currentQuestion: response.data.question,
        questionNumber: 1,
        totalQuestions: 10,
        startTime: Date.now()
      }));
      
      toast.info(`Starting ${selectedSubject} assessment! Good luck!`);
      navigate(`/assessment/${response.data.assessment_id}`);
    } catch (error) {
      console.error('Error starting assessment:', error);
      toast.error('Failed to start assessment. Please try again.');
    } finally {
      setStartingAssessment(false);
    }
  };

  const getStreakDays = () => {
    if (assessments.length === 0) return 0;
    
    const sortedAssessments = [...assessments].sort((a, b) => 
      new Date(b.started_at) - new Date(a.started_at)
    );
    
    let streak = 0;
    let currentDate = new Date();
    
    for (const assessment of sortedAssessments) {
      const assessmentDate = new Date(assessment.started_at);
      const dayDiff = Math.floor((currentDate - assessmentDate) / (1000 * 60 * 60 * 24));
      
      if (dayDiff <= 1) {
        streak++;
        currentDate = assessmentDate;
      } else {
        break;
      }
    }
    
    return streak;
  };

  const getPerformanceTrend = () => {
    const completed = assessments.filter(a => a.status === 'completed').slice(-5);
    if (completed.length < 2) return 'stable';
    
    const recent = completed.slice(-3);
    const older = completed.slice(0, -3);
    
    const recentAvg = recent.reduce((sum, a) => sum + a.score, 0) / recent.length;
    const olderAvg = older.reduce((sum, a) => sum + a.score, 0) / older.length;
    
    if (recentAvg > olderAvg + 0.5) return 'improving';
    if (recentAvg < olderAvg - 0.5) return 'declining';
    return 'stable';
  };

  const performanceTrend = getPerformanceTrend();

  if (loading) {
    return (
      <Box sx={{ p: 3 }}>
        <Grid container spacing={3}>
          {[1, 2, 3, 4].map((item) => (
            <Grid item xs={12} sm={6} md={3} key={item}>
              <Skeleton variant="rectangular" height={150} sx={{ borderRadius: 2 }} />
            </Grid>
          ))}
        </Grid>
      </Box>
    );
  }

  return (
    <Box sx={{ p: 3 }}>
      {/* Welcome Section */}
      <Fade in timeout={500}>
        <Box sx={{ mb: 4 }}>
          <Typography variant="h4" gutterBottom sx={{ fontWeight: 700 }}>
            Welcome back, {user.name}! 👋
          </Typography>
          <Typography variant="body1" color="text.secondary">
            Ready to challenge yourself today?
          </Typography>
        </Box>
      </Fade>

      {/* Stats Cards */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} sm={6} md={3}>
          <Zoom in timeout={300}>
            <MotionCard
              whileHover={{ scale: 1.02 }}
              sx={{
                background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                color: 'white',
                height: '100%'
              }}
            >
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                  <AssessmentIcon fontSize="large" />
                  <Typography variant="h6" sx={{ ml: 1 }}>
                    Assessments
                  </Typography>
                </Box>
                <Typography variant="h3" sx={{ fontWeight: 700, mb: 1 }}>
                  {liveStats.completed_assessments}
                </Typography>
                <Typography variant="body2" sx={{ opacity: 0.9 }}>
                  Completed
                </Typography>
              </CardContent>
            </MotionCard>
          </Zoom>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Zoom in timeout={400}>
            <MotionCard
              whileHover={{ scale: 1.02 }}
              sx={{
                background: 'linear-gradient(135deg, #fa709a 0%, #fee140 100%)',
                color: 'white',
                height: '100%'
              }}
            >
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                  <School fontSize="large" />
                  <Typography variant="h6" sx={{ ml: 1 }}>
                    Average Score
                  </Typography>
                </Box>
                <Typography variant="h3" sx={{ fontWeight: 700, mb: 1 }}>
                  {liveStats.average_score}
                </Typography>
                <Box sx={{ display: 'flex', alignItems: 'center' }}>
                  {performanceTrend === 'improving' && (
                    <TrendingUp sx={{ mr: 0.5 }} />
                  )}
                  <Typography variant="body2" sx={{ opacity: 0.9 }}>
                    {performanceTrend === 'improving' ? 'Improving!' : 'Keep going!'}
                  </Typography>
                </Box>
              </CardContent>
            </MotionCard>
          </Zoom>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Zoom in timeout={500}>
            <MotionCard
              whileHover={{ scale: 1.02 }}
              sx={{
                background: 'linear-gradient(135deg, #a8edea 0%, #fed6e3 100%)',
                color: '#333',
                height: '100%'
              }}
            >
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                  <LocalFireDepartment fontSize="large" color="error" />
                  <Typography variant="h6" sx={{ ml: 1 }}>
                    Streak
                  </Typography>
                </Box>
                <Typography variant="h3" sx={{ fontWeight: 700, mb: 1 }}>
                  {getStreakDays()}
                </Typography>
                <Typography variant="body2" sx={{ opacity: 0.8 }}>
                  Days
                </Typography>
              </CardContent>
            </MotionCard>
          </Zoom>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Zoom in timeout={600}>
            <MotionCard
              whileHover={{ scale: 1.02 }}
              sx={{
                background: 'linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%)',
                color: '#333',
                height: '100%'
              }}
            >
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                  <EmojiEvents fontSize="large" color="warning" />
                  <Typography variant="h6" sx={{ ml: 1 }}>
                    Recent Score
                  </Typography>
                </Box>
                <Typography variant="h3" sx={{ fontWeight: 700, mb: 1 }}>
                  {liveStats.recent_score}/10
                </Typography>
                <Typography variant="body2" sx={{ opacity: 0.8 }}>
                  Last assessment
                </Typography>
              </CardContent>
            </MotionCard>
          </Zoom>
        </Grid>
      </Grid>

      {/* Start Assessment Card */}
      <Fade in timeout={700}>
        <Card
          sx={{
            mb: 4,
            background: 'linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%)',
            overflow: 'hidden',
            position: 'relative'
          }}
        >
          <CardContent sx={{ p: 4 }}>
            <Grid container spacing={3} alignItems="center">
              <Grid item xs={12} md={8}>
                <Typography variant="h5" gutterBottom sx={{ fontWeight: 600 }}>
                  Ready for a new challenge?
                </Typography>
                <Typography variant="body1" color="text.secondary" sx={{ mb: 3 }}>
                  Our adaptive AI will adjust the difficulty based on your performance, 
                  ensuring you're always learning at the perfect level.
                </Typography>
                <Button
                  variant="contained"
                  size="large"
                  startIcon={<PlayArrowRounded />}
                  onClick={startNewAssessment}
                  disabled={startingAssessment}
                  sx={{
                    background: 'linear-gradient(45deg, #667eea 30%, #764ba2 90%)',
                    color: 'white',
                    px: 4,
                    py: 1.5,
                    fontSize: '1.1rem',
                    '&:hover': {
                      background: 'linear-gradient(45deg, #764ba2 30%, #667eea 90%)',
                    }
                  }}
                >
                  {startingAssessment ? 'Starting...' : 'Start New Assessment'}
                </Button>
              </Grid>
              <Grid item xs={12} md={4} sx={{ textAlign: 'center' }}>
                <Box
                  component="img"
                  src="https://cdn-icons-png.flaticon.com/512/3749/3749784.png"
                  alt="Assessment"
                  sx={{ width: '60%', maxWidth: 200, opacity: 0.8 }}
                />
              </Grid>
            </Grid>
          </CardContent>
        </Card>
      </Fade>

      {/* Recent Assessments */}
      <Fade in timeout={800}>
        <Card>
          <CardContent>
            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
              <Typography variant="h6" sx={{ fontWeight: 600 }}>
                Recent Assessments
              </Typography>
              <Button
                startIcon={<AnalyticsIcon />}
                onClick={() => navigate('/analytics')}
                sx={{ textTransform: 'none' }}
              >
                View Detailed Analytics
              </Button>
            </Box>
            
            {assessments.length === 0 ? (
              <Box sx={{ textAlign: 'center', py: 4 }}>
                <Typography variant="body1" color="text.secondary">
                  No assessments yet. Start your first one above!
                </Typography>
              </Box>
            ) : (
              <TableContainer component={Paper} elevation={0} sx={{ border: '1px solid #e0e0e0' }}>
                <Table>
                  <TableHead>
                    <TableRow sx={{ backgroundColor: '#f5f5f5' }}>
                      <TableCell sx={{ fontWeight: 600 }}>Date</TableCell>
                      <TableCell sx={{ fontWeight: 600 }}>Subject</TableCell>
                      <TableCell sx={{ fontWeight: 600 }}>Score</TableCell>
                      <TableCell sx={{ fontWeight: 600 }}>Status</TableCell>
                      <TableCell sx={{ fontWeight: 600 }}>Difficulty Range</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {assessments.slice(0, 5).map((assessment) => {
                      const difficultyRange = assessment.adaptive_path?.length > 0
                        ? `${Math.min(...assessment.adaptive_path.map(p => p.difficulty))} - ${Math.max(...assessment.adaptive_path.map(p => p.difficulty))}`
                        : 'N/A';
                      
                      return (
                        <TableRow key={assessment._id} hover>
                          <TableCell>
                            {new Date(assessment.started_at).toLocaleDateString()}
                          </TableCell>
                          <TableCell>
                            <Chip
                              label={assessment.subject}
                              size="small"
                              sx={{ bgcolor: '#e3f2fd', color: '#1976d2' }}
                            />
                          </TableCell>
                          <TableCell>
                            {assessment.status === 'completed' ? (
                              <Box sx={{ display: 'flex', alignItems: 'center' }}>
                                <Typography variant="body2" sx={{ fontWeight: 600 }}>
                                  {assessment.score}/{assessment.total_questions}
                                </Typography>
                                <LinearProgress
                                  variant="determinate"
                                  value={(assessment.score / assessment.total_questions) * 100}
                                  sx={{ ml: 2, width: 60, height: 6, borderRadius: 3 }}
                                />
                              </Box>
                            ) : (
                              <Typography variant="body2" color="text.secondary">-</Typography>
                            )}
                          </TableCell>
                          <TableCell>
                            <Chip
                              label={assessment.status}
                              size="small"
                              color={assessment.status === 'completed' ? 'success' : 'warning'}
                            />
                          </TableCell>
                          <TableCell>
                            <Typography variant="body2" color="text.secondary">
                              {difficultyRange}
                            </Typography>
                          </TableCell>
                        </TableRow>
                      );
                    })}
                  </TableBody>
                </Table>
              </TableContainer>
            )}
          </CardContent>
        </Card>
      </Fade>

      {/* Subject Selection Dialog */}
      <Dialog open={openSubjectDialog} onClose={() => setOpenSubjectDialog(false)}>
        <DialogTitle>Select Subject</DialogTitle>
        <DialogContent sx={{ minWidth: 300, pt: 2 }}>
          <FormControl fullWidth>
            <InputLabel>Subject</InputLabel>
            <Select
              value={selectedSubject}
              label="Subject"
              onChange={(e) => setSelectedSubject(e.target.value)}
            >
              <MenuItem value="Mathematics">Mathematics</MenuItem>
              <MenuItem value="Physics">Physics</MenuItem>
              <MenuItem value="Biology">Biology</MenuItem>
              <MenuItem value="Chemistry">Chemistry</MenuItem>
              <MenuItem value="English">English</MenuItem>
              <MenuItem value="Social Studies">Social Studies</MenuItem>
            </Select>
          </FormControl>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setOpenSubjectDialog(false)}>Cancel</Button>
          <Button 
            onClick={handleStartAssessment} 
            variant="contained"
            disabled={startingAssessment}
          >
            {startingAssessment ? 'Starting...' : 'Start Assessment'}
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default StudentDashboard;