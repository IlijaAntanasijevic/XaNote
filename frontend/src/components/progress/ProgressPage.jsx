import { useState } from 'react'
import SessionHistory from './SessionHistory'
import ExerciseProgress from './ExerciseProgress'
import './ProgressPage.css'

const ProgressPage = () => {
  const [activeTab, setActiveTab] = useState('history') // 'history' or 'exercise'

  return (
    <>
      <h1>Progress</h1>

      <div className="progress-tabs">
        <button aria-pressed={activeTab === 'history'} onClick={() => setActiveTab('history')}>
          Workouts
        </button>
        <button aria-pressed={activeTab === 'exercise'} onClick={() => setActiveTab('exercise')}>
          Exercises
        </button>
      </div>

      {activeTab === 'history' ? <SessionHistory /> : <ExerciseProgress />}
    </>
  )
}

export default ProgressPage
