import React, { useState } from 'react';
import {
  Box,
  Paper,
  Typography,
  LinearProgress,
  Chip,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Divider,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  Alert,
  CircularProgress
} from '@mui/material';
import {
  CheckCircle,
  Error,
  Warning,
  Lightbulb,
  ExpandMore,
  Psychology,
  Create,
  Star
} from '@mui/icons-material';

const EssayGrading = ({ gradingReport, loading }) => {
  const [expanded, setExpanded] = useState('score');

  const handleChange = (panel) => (event, isExpanded) => {
    setExpanded(isExpanded ? panel : false);
  };

  if (loading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', p: 4 }}>
        <CircularProgress />
        <Typography sx={{ ml: 2 }}>Analyzing your response...</Typography>
      </Box>
    );
  }

  if (!gradingReport) {
    return null;
  }

  const getScoreColor = (percentage) => {
    if (percentage >= 80) return 'success';
    if (percentage >= 60) return 'warning';
    return 'error';
  };

  return (
    <Box>
      {/* Overall Score */}
      <Paper sx={{ p: 3, mb: 3, background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' }}>
        <Typography variant="h4" sx={{ color: 'white', mb: 1 }}>
          Score: {gradingReport.total_score}/{gradingReport.max_score}
        </Typography>
        <LinearProgress
          variant="determinate"
          value={gradingReport.percentage}
          sx={{
            height: 10,
            borderRadius: 5,
            bgcolor: 'rgba(255,255,255,0.3)',
            '& .MuiLinearProgress-bar': {
              bgcolor: 'white'
            }
          }}
        />
        <Typography variant="body2" sx={{ color: 'white', mt: 1 }}>
          {gradingReport.percentage}% - 
          {gradingReport.percentage >= 80 ? ' Excellent!' : 
           gradingReport.percentage >= 60 ? ' Good effort!' : ' Needs improvement'}
        </Typography>
      </Paper>

      {/* Detailed Breakdown */}
      <Accordion expanded={expanded === 'score'} onChange={handleChange('score')}>
        <AccordionSummary expandIcon={<ExpandMore />}>
          <Typography sx={{ fontWeight: 600 }}>
            <Psychology sx={{ mr: 1, verticalAlign: 'middle' }} />
            Score Breakdown
          </Typography>
        </AccordionSummary>
        <AccordionDetails>
          <List>
            {Object.entries(gradingReport.components).map(([component, data]) => (
              <ListItem key={component}>
                <ListItemText
                  primary={component.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())}
                  secondary={
                    <LinearProgress
                      variant="determinate"
                      value={data.percentage}
                      sx={{ mt: 1 }}
                      color={getScoreColor(data.percentage)}
                    />
                  }
                />
                <Chip
                  label={`${data.percentage}%`}
                  color={getScoreColor(data.percentage)}
                  size="small"
                />
              </ListItem>
            ))}
          </List>
        </AccordionDetails>
      </Accordion>

      {/* Feedback */}
      <Accordion expanded={expanded === 'feedback'} onChange={handleChange('feedback')}>
        <AccordionSummary expandIcon={<ExpandMore />}>
          <Typography sx={{ fontWeight: 600 }}>
            <Lightbulb sx={{ mr: 1, verticalAlign: 'middle' }} />
            Feedback
          </Typography>
        </AccordionSummary>
        <AccordionDetails>
          <List>
            {gradingReport.feedback.map((item, index) => (
              <ListItem key={index}>
                <ListItemIcon>
                  <Create color="primary" />
                </ListItemIcon>
                <ListItemText primary={item} />
              </ListItem>
            ))}
          </List>
        </AccordionDetails>
      </Accordion>

      {/* Strengths */}
      {gradingReport.strengths.length > 0 && (
        <Accordion expanded={expanded === 'strengths'} onChange={handleChange('strengths')}>
          <AccordionSummary expandIcon={<ExpandMore />}>
            <Typography sx={{ fontWeight: 600 }}>
              <Star sx={{ mr: 1, verticalAlign: 'middle', color: '#4caf50' }} />
              Your Strengths
            </Typography>
          </AccordionSummary>
          <AccordionDetails>
            <List>
              {gradingReport.strengths.map((strength, index) => (
                <ListItem key={index}>
                  <ListItemIcon>
                    <CheckCircle color="success" />
                  </ListItemIcon>
                  <ListItemText primary={strength} />
                </ListItem>
              ))}
            </List>
          </AccordionDetails>
        </Accordion>
      )}

      {/* Areas for Improvement */}
      {gradingReport.improvements.length > 0 && (
        <Accordion expanded={expanded === 'improvements'} onChange={handleChange('improvements')}>
          <AccordionSummary expandIcon={<ExpandMore />}>
            <Typography sx={{ fontWeight: 600 }}>
              <Error sx={{ mr: 1, verticalAlign: 'middle', color: '#ff9800' }} />
              Areas for Improvement
            </Typography>
          </AccordionSummary>
          <AccordionDetails>
            <List>
              {gradingReport.improvements.map((item, index) => (
                <ListItem key={index}>
                  <ListItemIcon>
                    <Warning color="warning" />
                  </ListItemIcon>
                  <ListItemText primary={item} />
                </ListItem>
              ))}
            </List>
          </AccordionDetails>
        </Accordion>
      )}

      {/* Warnings */}
      {gradingReport.warnings && gradingReport.warnings.length > 0 && (
        <Alert severity="warning" sx={{ mt: 2 }}>
          <Typography variant="subtitle2" gutterBottom>Attention:</Typography>
          {gradingReport.warnings.map((warning, index) => (
            <Typography key={index} variant="body2">• {warning}</Typography>
          ))}
        </Alert>
      )}
    </Box>
  );
};

export default EssayGrading;