import api from './api';

export const assessmentService = {
  startAssessment: (data) => {
    return api.post('/assessment/start', data);
  },

  submitAnswer: (data) => {
    return api.post('/assessment/submit-answer', data);
  },

  getHistory: () => {
    return api.get('/assessment/history');
  },

  getAssessmentDetails: (assessmentId) => {
    return api.get(`/assessment/${assessmentId}`);
  },

  getLiveStats: () => {
    return api.get('/assessment/live-stats');
  }
};