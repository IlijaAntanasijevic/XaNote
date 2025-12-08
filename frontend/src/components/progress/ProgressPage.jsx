import { useState } from 'react'
import SessionHistory from './SessionHistory'
import ExerciseProgress from './ExerciseProgress'
import './ProgressPage.css'

const ProgressPage = () => {
  const [activeTab, setActiveTab] = useState('history') // 'history' or 'exercise'

  return (
    <div className="page-container">
      <h1>Progress Tracking</h1>
      
      <div className="progress-tabs">
        <button
          className={`tab-button ${activeTab === 'history' ? 'active' : ''}`}
          onClick={() => setActiveTab('history')}
        >
          Workout History
        </button>
        <button
          className={`tab-button ${activeTab === 'exercise' ? 'active' : ''}`}
          onClick={() => setActiveTab('exercise')}
        >
          Exercise Progress
        </button>
      </div>

      <div className="progress-content">
        {activeTab === 'history' && <SessionHistory />}
        {activeTab === 'exercise' && <ExerciseProgress />}
      </div>
    </div>
  )
}

export default ProgressPage
