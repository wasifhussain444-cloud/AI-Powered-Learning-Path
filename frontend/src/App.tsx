/**
 * AI-Powered Personalized Learning Path Generator
 * Author: Ahmed Ziauddin
 * Powered by: EnochTech
 */

import React, { useState } from 'react';
import axios from 'axios';
import './App.css';

interface Course {
  id: string;
  title: string;
  description: string;
  category: string;
  difficulty: string;
  duration_hours: number;
  prerequisites: string[];
  skills_covered: string[];
  rating: number;
}

interface LearningPath {
  student_name: string;
  recommended_courses: Course[];
  total_duration_weeks: number;
  personalization_score: number;
  reasoning: string;
}

interface StudentProfile {
  name: string;
  current_level: string;
  interests: string[];
  learning_style: string;
  goals: string[];
  available_hours_per_week: number;
  preferred_difficulty: string;
}

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

function App() {
  const [studentProfile, setStudentProfile] = useState<StudentProfile>({
    name: '',
    current_level: 'beginner',
    interests: [],
    learning_style: 'visual',
    goals: [],
    available_hours_per_week: 10,
    preferred_difficulty: 'medium'
  });

  const [interestInput, setInterestInput] = useState('');
  const [goalInput, setGoalInput] = useState('');
  const [learningPath, setLearningPath] = useState<LearningPath | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleAddInterest = () => {
    if (interestInput.trim() && !studentProfile.interests.includes(interestInput.trim())) {
      setStudentProfile({
        ...studentProfile,
        interests: [...studentProfile.interests, interestInput.trim()]
      });
      setInterestInput('');
    }
  };

  const handleRemoveInterest = (interest: string) => {
    setStudentProfile({
      ...studentProfile,
      interests: studentProfile.interests.filter(i => i !== interest)
    });
  };

  const handleAddGoal = () => {
    if (goalInput.trim() && !studentProfile.goals.includes(goalInput.trim())) {
      setStudentProfile({
        ...studentProfile,
        goals: [...studentProfile.goals, goalInput.trim()]
      });
      setGoalInput('');
    }
  };

  const handleRemoveGoal = (goal: string) => {
    setStudentProfile({
      ...studentProfile,
      goals: studentProfile.goals.filter(g => g !== goal)
    });
  };

  const handleGenerateLearningPath = async () => {
    if (!studentProfile.name.trim()) {
      setError('Please enter your name');
      return;
    }

    if (studentProfile.interests.length === 0) {
      setError('Please add at least one interest');
      return;
    }

    if (studentProfile.goals.length === 0) {
      setError('Please add at least one learning goal');
      return;
    }

    setLoading(true);
    setError('');

    try {
      const response = await axios.post(`${API_URL}/generate-learning-path`, studentProfile);
      setLearningPath(response.data);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to generate learning path. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setStudentProfile({
      name: '',
      current_level: 'beginner',
      interests: [],
      learning_style: 'visual',
      goals: [],
      available_hours_per_week: 10,
      preferred_difficulty: 'medium'
    });
    setLearningPath(null);
    setError('');
  };

  return (
    <div className="App">
      <header className="header">
        <h1>AI-Powered Learning Path Generator</h1>
        <p className="subtitle">Personalized course recommendations tailored for each student</p>
        <div className="author-info">
          <p>Author: Ahmed Ziauddin | Powered by EnochTech</p>
        </div>
      </header>

      <div className="container">
        {!learningPath ? (
          <div className="form-container">
            <h2>Tell Us About Yourself</h2>

            <div className="form-group">
              <label>Your Name *</label>
              <input
                type="text"
                value={studentProfile.name}
                onChange={(e) => setStudentProfile({ ...studentProfile, name: e.target.value })}
                placeholder="Enter your name"
                className="input-field"
              />
            </div>

            <div className="form-group">
              <label>Current Level *</label>
              <select
                value={studentProfile.current_level}
                onChange={(e) => setStudentProfile({ ...studentProfile, current_level: e.target.value })}
                className="select-field"
              >
                <option value="beginner">Beginner</option>
                <option value="intermediate">Intermediate</option>
                <option value="advanced">Advanced</option>
              </select>
            </div>

            <div className="form-group">
              <label>Learning Interests *</label>
              <div className="input-group">
                <input
                  type="text"
                  value={interestInput}
                  onChange={(e) => setInterestInput(e.target.value)}
                  onKeyPress={(e) => e.key === 'Enter' && handleAddInterest()}
                  placeholder="e.g., Machine Learning, Web Development"
                  className="input-field"
                />
                <button onClick={handleAddInterest} className="btn-add">Add</button>
              </div>
              <div className="tags-container">
                {studentProfile.interests.map((interest) => (
                  <span key={interest} className="tag">
                    {interest}
                    <button onClick={() => handleRemoveInterest(interest)} className="tag-remove">×</button>
                  </span>
                ))}
              </div>
            </div>

            <div className="form-group">
              <label>Learning Style</label>
              <select
                value={studentProfile.learning_style}
                onChange={(e) => setStudentProfile({ ...studentProfile, learning_style: e.target.value })}
                className="select-field"
              >
                <option value="visual">Visual (Videos, Diagrams)</option>
                <option value="auditory">Auditory (Lectures, Podcasts)</option>
                <option value="kinesthetic">Kinesthetic (Hands-on, Projects)</option>
                <option value="reading">Reading (Books, Articles)</option>
              </select>
            </div>

            <div className="form-group">
              <label>Learning Goals *</label>
              <div className="input-group">
                <input
                  type="text"
                  value={goalInput}
                  onChange={(e) => setGoalInput(e.target.value)}
                  onKeyPress={(e) => e.key === 'Enter' && handleAddGoal()}
                  placeholder="e.g., Get a job in AI, Build a portfolio"
                  className="input-field"
                />
                <button onClick={handleAddGoal} className="btn-add">Add</button>
              </div>
              <div className="tags-container">
                {studentProfile.goals.map((goal) => (
                  <span key={goal} className="tag">
                    {goal}
                    <button onClick={() => handleRemoveGoal(goal)} className="tag-remove">×</button>
                  </span>
                ))}
              </div>
            </div>

            <div className="form-group">
              <label>Available Hours per Week: {studentProfile.available_hours_per_week} hours</label>
              <input
                type="range"
                min="5"
                max="40"
                value={studentProfile.available_hours_per_week}
                onChange={(e) => setStudentProfile({ ...studentProfile, available_hours_per_week: parseInt(e.target.value) })}
                className="slider"
              />
            </div>

            <div className="form-group">
              <label>Preferred Difficulty</label>
              <select
                value={studentProfile.preferred_difficulty}
                onChange={(e) => setStudentProfile({ ...studentProfile, preferred_difficulty: e.target.value })}
                className="select-field"
              >
                <option value="beginner">Easy (Beginner-friendly)</option>
                <option value="intermediate">Medium (Some challenge)</option>
                <option value="advanced">Hard (Advanced concepts)</option>
              </select>
            </div>

            {error && <div className="error-message">{error}</div>}

            <button
              onClick={handleGenerateLearningPath}
              disabled={loading}
              className="btn-generate"
            >
              {loading ? 'Generating Your Path...' : 'Generate My Learning Path'}
            </button>
          </div>
        ) : (
          <div className="results-container">
            <div className="results-header">
              <h2>Your Personalized Learning Path</h2>
              <div className="score-badge">
                Personalization Score: {learningPath.personalization_score}%
              </div>
            </div>

            <div className="student-info">
              <h3>Hello, {learningPath.student_name}!</h3>
              <p className="reasoning">{learningPath.reasoning}</p>
              <p className="duration">
                Total Duration: <strong>{learningPath.total_duration_weeks} weeks</strong>
              </p>
            </div>

            <div className="courses-grid">
              {learningPath.recommended_courses.map((course, index) => (
                <div key={course.id} className="course-card">
                  <div className="course-number">{index + 1}</div>
                  <h3>{course.title}</h3>
                  <p className="course-description">{course.description}</p>

                  <div className="course-meta">
                    <span className={`badge difficulty-${course.difficulty}`}>
                      {course.difficulty}
                    </span>
                    <span className="badge category">{course.category}</span>
                  </div>

                  <div className="course-details">
                    <div className="detail-item">
                      <strong>Duration:</strong> {course.duration_hours} hours
                    </div>
                    <div className="detail-item">
                      <strong>Rating:</strong> ⭐ {course.rating}/5.0
                    </div>
                  </div>

                  <div className="skills-section">
                    <strong>Skills You'll Learn:</strong>
                    <div className="skills-tags">
                      {course.skills_covered.map((skill) => (
                        <span key={skill} className="skill-tag">{skill}</span>
                      ))}
                    </div>
                  </div>

                  {course.prerequisites.length > 0 && (
                    <div className="prerequisites">
                      <strong>Prerequisites:</strong> {course.prerequisites.join(', ')}
                    </div>
                  )}
                </div>
              ))}
            </div>

            <button onClick={handleReset} className="btn-reset">
              Create Another Learning Path
            </button>
          </div>
        )}
      </div>

      <footer className="footer">
        <p>&copy; 2024 AI Learning Path Generator | Author: Ahmed Ziauddin | Powered by EnochTech</p>
      </footer>
    </div>
  );
}

export default App;
