import api from './api';

export const advancedAssessmentService = {
  generateMultimodalQuestion: async (data) => {
    return api.post('/advanced/generate-multimodal', data);
  },

  generateCrossSubjectQuestion: async (subjects, difficulty) => {
    return api.post('/advanced/generate-cross-subject', {
      subjects,
      difficulty
    });
  },

  generateCurrentEventsQuestion: async (subject, difficulty) => {
    return api.post('/advanced/generate-current-events', {
      subject,
      difficulty
    });
  },

  gradeEssay: async (question, answer, keysConcepts = [], referenceAnswer = null) => {
    return api.post('/advanced/grade-essay', {
      question,
      answer,
      key_concepts: keysConcepts,
      reference_answer: referenceAnswer
    });
  },

  checkMemorization: async (answer, referenceText) => {
    return api.post('/advanced/check-memorization', {
      answer,
      reference_text: referenceText
    });
  }
};