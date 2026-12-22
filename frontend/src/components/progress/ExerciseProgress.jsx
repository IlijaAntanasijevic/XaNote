import { useState, useEffect } from 'react'
import progressService from '../../services/progressService'
import exerciseService from '../../services/exerciseService'
import ProgressList from './ProgressList'

/**
 * ExerciseProgress Component
 * 
 * Displays exercise history with filtering capability.
 * Shows weight and rep progression over time as a trend and a list.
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
      setError(null)
      const data = await exerciseService.getAll()
      setExercises(data)
      
      // Auto-select first exercise if available
      if (data.length > 0) {
        setSelectedExerciseId(data[0].id)
      }
    } catch (err) {
      console.error('Failed to load exercises:', err)
      setError('Couldn\'t load your exercises.')
    } finally {
      setLoadingExercises(false)
    }
  }

  const loadExerciseProgression = async () => {
    if (!selectedExerciseId) return

    try {
      setLoading(true)
      setError(null)
      const data = await progressService.getExerciseProgress(selectedExerciseId)
      setProgressionData(data)
    } catch (err) {
      console.error('Failed to load exercise progression:', err)
      setError('Couldn\'t load the progress of this exercise.')
      setProgressionData(null)
    } finally {
      setLoading(false)
    }
  }

  const handleExerciseChange = (e) => {
    setSelectedExerciseId(e.target.value)
  }

  if (loadingExercises) {
    return <p className="state">Loading…</p>
  }

  if (exercises.length === 0 && !error) {
    return <p className="state">Create an exercise and log it in a workout to follow its progress.</p>
  }

  return (
    <>
      {exercises.length > 0 && (
        <select
          className="field"
          value={selectedExerciseId}
          onChange={handleExerciseChange}
          aria-label="Exercise"
        >
          {exercises.map((exercise) => (
            <option key={exercise.id} value={exercise.id}>
              {exercise.name}
            </option>
          ))}
        </select>
      )}

      {error ? (
        <div className="state">
          <p>{error}</p>
          <button onClick={selectedExerciseId ? loadExerciseProgression : loadExercises} className="btn">
            Try again
          </button>
        </div>
      ) : loading ? (
        <p className="state">Loading…</p>
      ) : progressionData?.progression?.length > 0 ? (
        <ProgressList progressionData={progressionData.progression} />
      ) : (
        <p className="state">No finished workout has this exercise yet.</p>
      )}
    </>
  )
}

export default ExerciseProgress
