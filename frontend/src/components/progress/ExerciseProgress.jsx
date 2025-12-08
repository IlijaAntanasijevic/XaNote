import { useState, useEffect } from 'react'
import progressService from '../../services/progressService'
import exerciseService from '../../services/exerciseService'
import ProgressTable from './ProgressTable'
import './ExerciseProgress.css'

/**
 * ExerciseProgress Component
 * 
 * Displays exercise history with filtering capability.
 * Shows weight and rep progression over time in a tabular view.
 * Allows user to select an exercise and view its progression data.
 * 
 * Requirements: 6.3, 6.4
 */
const ExerciseProgress = () => {
  const [exercises, setExercises] = useState([])
  const [selectedExerciseId, setSelectedExerciseId] = useState('')
  const [progressionData, setProgressionData] = useState(null)
  const [loading, setLoading] = useState(false)
  const [loadingExercises, setLoadingExercises] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    loadExercises()
  }, [])

  useEffect(() => {
    if (selectedExerciseId) {
      loadExerciseProgression()
    } else {
      setProgressionData(null)
    }
  }, [selectedExerciseId])

  const loadExercises = async () => {
    try {
      setLoadingExercises(true)
      const data = await exerciseService.getAll()
      setExercises(data)
      
      // Auto-select first exercise if available
      if (data.length > 0) {
        setSelectedExerciseId(data[0].id)
      }
    } catch (err) {
      console.error('Failed to load exercises:', err)
      setError('Failed to load exercises. Please try again.')
    } finally {
      setLoadingExercises(false)
    }
  }

  const loadExerciseProgression = async () => {
    if (!selectedExerciseId) return

    try {
      setLoading(true)
      setError(null)
      console.log('Loading progression for exercise:', selectedExerciseId)
      const data = await progressService.getExerciseProgress(selectedExerciseId)
      console.log('Progression data received:', data)
      console.log('Number of progression entries:', data?.progression?.length || 0)
      setProgressionData(data)
    } catch (err) {
      console.error('Failed to load exercise progression:', err)
      setError('Failed to load exercise progression. Please try again.')
      setProgressionData(null)
    } finally {
      setLoading(false)
    }
  }

  const handleExerciseChange = (e) => {
    setSelectedExerciseId(e.target.value)
  }

  if (loadingExercises) {
    return (
      <div className="exercise-progress">
        <div className="loading-state">
          <p>Loading exercises...</p>
        </div>
      </div>
    )
  }

  if (exercises.length === 0) {
    return (
      <div className="exercise-progress">
        <div className="empty-state">
          <div className="empty-state-icon">💪</div>
          <h3 className="empty-state-title">No Exercises Yet</h3>
          <p className="empty-state-message">
            Create some exercises first to track your progress!
          </p>
        </div>
      </div>
    )
  }

  const selectedExercise = exercises.find(ex => ex.id === selectedExerciseId)

  return (
    <div className="exercise-progress">
      <div className="exercise-selector">
        <label htmlFor="exercise-select" className="exercise-selector-label">
          Select Exercise
        </label>
        <select
          id="exercise-select"
          className="exercise-select"
          value={selectedExerciseId}
          onChange={handleExerciseChange}
          disabled={loadingExercises}
        >
          {exercises.map((exercise) => (
            <option key={exercise.id} value={exercise.id}>
              {exercise.name}
            </option>
          ))}
        </select>
      </div>

      {error && (
        <div className="error-state">
          <p>{error}</p>
          <button onClick={loadExerciseProgression} className="btn btn-secondary">
            Retry
          </button>
        </div>
      )}

      {loading && (
        <div className="loading-state">
          <p>Loading progression data...</p>
        </div>
      )}

      {!loading && !error && selectedExercise && (
        <>
          <div className="exercise-progress-header">
            <h2 className="exercise-progress-title">{selectedExercise.name}</h2>
            <p className="exercise-progress-subtitle">
              {progressionData?.progression?.length || 0} workout sessions
            </p>
          </div>

          <div className="progress-content">
            {progressionData && progressionData.progression && progressionData.progression.length > 0 ? (
              <ProgressTable progressionData={progressionData.progression} />
            ) : (
              <div className="empty-state">
                <p className="empty-state-message">
                  No workout data yet for this exercise. Complete a workout to start tracking!
                </p>
              </div>
            )}
          </div>
        </>
      )}
    </div>
  )
}

export default ExerciseProgress
