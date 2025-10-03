import React, { useState, useEffect } from 'react';
import { Line, Bar, Doughnut } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend
} from 'chart.js';
import api from '../services/api';

// Register ChartJS components
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend
);

const StudentAnalytics = ({ studentId, isTeacherView = false }) => {
  const [analytics, setAnalytics] = useState(null);
  const [learningGaps, setLearningGaps] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchAnalytics();
  }, [studentId]);

  const fetchAnalytics = async () => {
    try {
      const [analyticsResponse, gapsResponse] = await Promise.all([
        api.get(`/analytics/student/${studentId}`),
        api.get(`/analytics/learning-gaps/${studentId}`)
      ]);
      
      setAnalytics(analyticsResponse.data);
      setLearningGaps(gapsResponse.data);
    } catch (error) {
      console.error('Error fetching analytics:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="loading">
        <div className="spinner"></div>
        <p>Loading analytics...</p>
      </div>
    );
  }

  if (!analytics) {
    return <div>No analytics data available</div>;
  }

  // Prepare chart data
  const scoreProgressData = {
    labels: analytics.improvement_trend.map((_, index) => `Assessment ${index + 1}`),
    datasets: [{
      label: 'Score',
      data: analytics.improvement_trend.map(item => item.score),
      borderColor: 'rgb(102, 126, 234)',
      backgroundColor: 'rgba(102, 126, 234, 0.1)',
      tension: 0.1
    }]
  };

  const topicPerformanceData = {
    labels: Object.keys(analytics.topic_performance),
    datasets: [{
      label: 'Accuracy (%)',
      data: Object.values(analytics.topic_performance).map(topic => topic.accuracy),
      backgroundColor: [
        'rgba(255, 99, 132, 0.6)',
        'rgba(54, 162, 235, 0.6)',
        'rgba(255, 206, 86, 0.6)',
        'rgba(75, 192, 192, 0.6)',
        'rgba(153, 102, 255, 0.6)',
      ],
      borderWidth: 1
    }]
  };

  const difficultyDistribution = analytics.difficulty_progression.reduce((acc, item) => {
    const level = item.difficulty <= 3 ? 'Easy' : item.difficulty <= 7 ? 'Medium' : 'Hard';
    acc[level] = (acc[level] || 0) + 1;
    return acc;
  }, {});

  const difficultyData = {
    labels: Object.keys(difficultyDistribution),
    datasets: [{
      data: Object.values(difficultyDistribution),
      backgroundColor: ['#4CAF50', '#FF9800', '#f44336'],
      borderWidth: 2
    }]
  };

  return (
    <div>
      <h1>{isTeacherView ? 'Student' : 'Your'} Analytics</h1>
      
      <div className="dashboard-grid">
        <div className="stat-card">
          <h3>{analytics.overall_accuracy.toFixed(1)}%</h3>
          <p>Overall Accuracy</p>
        </div>
        
        <div className="stat-card">
          <h3>{analytics.average_score.toFixed(1)}</h3>
          <p>Average Score</p>
        </div>
        
        <div className="stat-card">
          <h3>{analytics.time_analysis.average_time_per_question.toFixed(0)}s</h3>
          <p>Avg Time/Question</p>
        </div>
      </div>
      
      <div className="chart-container">
        <h2>Score Progress</h2>
        <Line 
          data={scoreProgressData}
          options={{
            responsive: true,
            plugins: {
              legend: {
                display: false
              },
              title: {
                display: true,
                text: 'Assessment Scores Over Time'
              }
            },
            scales: {
              y: {
                beginAtZero: true,
                max: 10
              }
            }
          }}
        />
      </div>
      
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '20px' }}>
        <div className="chart-container">
          <h2>Topic Performance</h2>
          <Bar
            data={topicPerformanceData}
            options={{
              responsive: true,
              plugins: {
                legend: {
                  display: false
                }
              },
              scales: {
                y: {
                  beginAtZero: true,
                  max: 100
                }
              }
            }}
          />
        </div>
        
        <div className="chart-container">
          <h2>Question Difficulty Distribution</h2>
          <Doughnut
            data={difficultyData}
            options={{
              responsive: true,
              plugins: {
                legend: {
                  position: 'bottom'
                }
              }
            }}
          />
        </div>
      </div>
      
      <div className="card">
        <h2>Strengths</h2>
        {analytics.strengths.length > 0 ? (
          <ul>
            {analytics.strengths.map((strength, index) => (
              <li key={index} style={{ marginBottom: '10px' }}>
                <strong>{strength}</strong> - Consistently high performance
              </li>
            ))}
          </ul>
        ) : (
          <p>Keep practicing to identify your strengths!</p>
        )}
      </div>
      
      <div className="card">
        <h2>Areas for Improvement</h2>
        {learningGaps.length > 0 ? (
          <div>
            {learningGaps.slice(0, 3).map((gap, index) => (
              <div key={index} style={{ marginBottom: '20px', padding: '15px', backgroundColor: '#f8f8f8', borderRadius: '8px' }}>
                <h3>{gap.topic}</h3>
                <p>Incorrect attempts: {gap.frequency}</p>
                <p>Average difficulty: {gap.average_difficulty.toFixed(1)}/10</p>
                {gap.examples.length > 0 && (
                  <div style={{ marginTop: '10px' }}>
                    <strong>Example question:</strong>
                    <p style={{ fontStyle: 'italic' }}>{gap.examples[0].question}</p>
                  </div>
                )}
              </div>
            ))}
          </div>
        ) : (
          <p>No significant learning gaps identified. Keep up the good work!</p>
        )}
      </div>
    </div>
  );
};

export default StudentAnalytics;