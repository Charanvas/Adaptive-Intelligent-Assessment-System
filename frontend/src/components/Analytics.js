import React from 'react';
import { useAuth } from '../context/AuthContext';
import { useSearchParams } from 'react-router-dom';
import StudentAnalytics from './StudentAnalytics';

const Analytics = () => {
  const { user } = useAuth();
  const [searchParams] = useSearchParams();
  const studentId = searchParams.get('studentId');

  if (user.role === 'student') {
    return <StudentAnalytics studentId={user.id} />;
  } else if (user.role === 'teacher' && studentId) {
    return <StudentAnalytics studentId={studentId} isTeacherView={true} />;
  }

  return (
    <div className="card">
      <h2>Analytics</h2>
      <p>Please select a student to view their analytics.</p>
    </div>
  );
};

export default Analytics;