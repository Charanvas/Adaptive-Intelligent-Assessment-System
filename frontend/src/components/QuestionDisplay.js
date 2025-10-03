import React from 'react';
import {
  Box,
  Typography,
  Button,
  TextField,
  Paper,
  styled
} from '@mui/material';
import { motion } from 'framer-motion';

const StyledOption = styled(Button)(({ theme, selected, showcorrect, iscorrect, isselectedwrong }) => ({
  // ... existing styles ...
}));

const QuestionDisplay = ({ question, selectedAnswer, onSelectAnswer, showResult, isCorrect }) => {
  const [essayAnswer, setEssayAnswer] = React.useState('');
  
  // Check question type
  const isEssay = question.type === 'essay';
  const isMultimodal = question.type === 'multimodal' || question.visual;
  
  if (isEssay) {
    return (
      <Box>
        <Typography variant="h5" sx={{ mb: 3 }}>
          {question.text}
        </Typography>
        
        <TextField
          fullWidth
          multiline
          rows={8}
          value={essayAnswer}
          onChange={(e) => {
            setEssayAnswer(e.target.value);
            onSelectAnswer(e.target.value);
          }}
          placeholder="Write your answer here..."
          disabled={showResult}
          sx={{ mb: 2 }}
        />
        
        {showResult && (
          <Paper sx={{ p: 2, mt: 2, bgcolor: 'background.default' }}>
            <Typography variant="subtitle2" gutterBottom>
              Your answer has been submitted for grading.
            </Typography>
          </Paper>
        )}
      </Box>
    );
  }
  
  return (
    <Box>
      {/* Display visual if present */}
      {isMultimodal && question.visual && (
        <Box sx={{ mb: 3, textAlign: 'center' }}>
          <img
            src={`data:image/${question.visual.format};base64,${question.visual.data}`}
            alt="Question visual"
            style={{ maxWidth: '100%', maxHeight: '400px', borderRadius: '8px' }}
          />
        </Box>
      )}
      
      <Typography 
        variant="h5" 
        sx={{ 
          mb: 4, 
          fontWeight: 500,
          lineHeight: 1.6,
          color: '#333'
        }}
      >
        {question.text}
      </Typography>
      
      <motion.div
        variants={containerVariants}
        initial="hidden"
        animate="visible"
      >
        {question.options.map((option, index) => {
          const isThisCorrectAnswer = question.correct_answer === index;
          const isThisSelectedWrong = selectedAnswer === index && !isThisCorrectAnswer;
          
          return (
            <motion.div key={index} variants={itemVariants}>
              <StyledOption
                selected={selectedAnswer === index}
                showcorrect={showResult ? 'true' : undefined}
                iscorrect={isThisCorrectAnswer ? 'true' : 'false'}
                isselectedwrong={isThisSelectedWrong ? 'true' : 'false'}
                onClick={() => !showResult && onSelectAnswer(index)}
                disabled={showResult}
                startIcon={
                  <Box
                    sx={{
                      width: 28,
                      height: 28,
                      borderRadius: '50%',
                      border: '2px solid',
                      borderColor: selectedAnswer === index && !showResult ? 'primary.main' : '#e0e0e0',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      backgroundColor: selectedAnswer === index && !showResult ? 'primary.main' : 'transparent',
                      color: selectedAnswer === index && !showResult ? 'white' : '#666',
                      fontWeight: 600,
                      fontSize: '0.9rem',
                      transition: 'all 0.3s ease',
                      ...(showResult && isThisCorrectAnswer && {
                        borderColor: '#4caf50',
                        backgroundColor: '#4caf50',
                        color: 'white'
                      }),
                      ...(showResult && isThisSelectedWrong && {
                        borderColor: '#f44336',
                        backgroundColor: '#f44336',
                        color: 'white'
                      })
                    }}
                  >
                    {String.fromCharCode(65 + index)}
                  </Box>
                }
              >
                <Typography sx={{ ml: 2 }}>
                  {option}
                </Typography>
              </StyledOption>
            </motion.div>
          );
        })}
      </motion.div>
    </Box>
  );
};

// Add container and item variants
const containerVariants = {
  hidden: { opacity: 0 },
  visible: {
    opacity: 1,
    transition: {
      staggerChildren: 0.1
    }
  }
};

const itemVariants = {
  hidden: { opacity: 0, x: -20 },
  visible: {
    opacity: 1,
    x: 0,
    transition: {
      type: "spring",
      stiffness: 100
    }
  }
};

export default QuestionDisplay;