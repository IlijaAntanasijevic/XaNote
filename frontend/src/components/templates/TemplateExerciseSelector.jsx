import { useState, useEffect } from 'react'
import exerciseService from '../../services/exerciseService'

const TemplateExerciseSelector = ({ selectedExercises, onExercisesChange }) => {
  const [availableExercises, setAvailableExercises] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    loadExercises()
  }, [])

  const loadExercises = async () => {
    try {
      setLoading(true)
      setError(null)
      const data = await exerciseService.getAll()
      setAvailableExercises(data.sort((a, b) => 
        a.name.localeCompare(b.name, undefined, { sensitivity: 'base' })
      ))
    } catch (err) {
      setError(err.response?.data?.error?.message || 'Failed to load exercises')
    } finally {
      setLoading(false)
    }
  }

  const handleAddExercise = (exercise) => {
    if (!selectedExercises.find(e => e.id === exercise.id)) {
      onExercisesChange([...selectedExercises, exercise])
    }
  }

  const handleRemoveExercise = (exerciseId) => {
    onExercisesChange(selectedExercises.filter(e => e.id !== exerciseId))
  }

  const handleMoveUp = (index) => {
    if (index > 0) {
      const newExercises = [...selectedExercises]
      const temp = newExercises[index]
      newExercises[index] = newExercises[index - 1]
      newExercises[index - 1] = temp
      onExercisesChange(newExercises)
    }
  }

  const handleMoveDown = (index) => {
    if (index < selectedExercises.length - 1) {
      const newExercises = [...selectedExercises]
      const temp = newExercises[index]
      newExercises[index] = newExercises[index + 1]
      newExercises[index + 1] = temp
      onExercisesChange(newExercises)
    }
  }

  const filteredExercises = availableExercises.filter(exercise => 
    !selectedExercises.find(e => e.id === exercise.id)
  )

  if (loading) {
    return <p className="state">Loading…</p>
  }

  if (error) {
    return <p className="error-message">{error}</p>
  }

  return (
    <>
      <h2 className="list-title">In this template</h2>
      {selectedExercises.length === 0 && (
        <p className="muted">Nothing yet, tap an exercise below to add it</p>
      )}
      <ul className="list cards">
        {selectedExercises.map((exercise, index) => (
          <li key={exercise.id} className="list-row movable">
            <span className="position">{index + 1}</span>
            <span className="name">{exercise.name}</span>
            <span className="row-actions">
              <button
                type="button"
                className="btn-square"
                onClick={() => handleMoveUp(index)}
                disabled={index === 0}
                aria-label={`Move ${exercise.name} up`}
              >
                ↑
              </button>
              <button
                type="button"
                className="btn-square"
                onClick={() => handleMoveDown(index)}
                disabled={index === selectedExercises.length - 1}
                aria-label={`Move ${exercise.name} down`}
              >
                ↓
              </button>
              <button
                type="button"
                className="btn-square"
                onClick={() => handleRemoveExercise(exercise.id)}
                aria-label={`Remove ${exercise.name}`}
              >
                ×
              </button>
            </span>
          </li>
        ))}
      </ul>

      <h2 className="list-title section-title">Add exercises</h2>
      {filteredExercises.length === 0 && (
        <p className="muted">
          {availableExercises.length === 0 ? 'Create exercises first' : 'All exercises are in this template'}
        </p>
      )}
      <ul className="list cards">
        {filteredExercises.map(exercise => (
          <li key={exercise.id}>
            <button
              type="button"
              className="list-row movable"
              onClick={() => handleAddExercise(exercise)}
              aria-label={`Add ${exercise.name}`}
            >
              <span className="name">{exercise.name}</span>
              <span className="btn-square" aria-hidden="true">+</span>
            </button>
          </li>
        ))}
      </ul>
    </>
  )
}

export default TemplateExerciseSelector
