import { useState, useEffect } from 'react'
import exerciseService from '../../services/exerciseService'

const ExerciseForm = ({ exercise, onSuccess, onCancel, onDelete }) => {
  const [name, setName] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [validationError, setValidationError] = useState(null)

  useEffect(() => {
    if (exercise) {
      setName(exercise.name)
    } else {
      // Reset form when exercise is null (creating new exercise)
      setName('')
      setError(null)
      setValidationError(null)
    }
  }, [exercise])

  const validateForm = () => {
    if (!name.trim()) {
      setValidationError('Enter a name')
      return false
    }
    
    if (name.trim().length < 2) {
      setValidationError('Use at least 2 characters')
      return false
    }
    
    if (name.trim().length > 100) {
      setValidationError('Use at most 100 characters')
      return false
    }
    
    setValidationError(null)
    return true
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    
    if (!validateForm()) {
      return
    }

    try {
      setLoading(true)
      setError(null)
      
      const exerciseData = { name: name.trim() }
      
      if (exercise) {
        await exerciseService.update(exercise.id, exerciseData)
      } else {
        await exerciseService.create(exerciseData)
      }
      
      setName('')
      onSuccess()
    } catch (err) {
      setError("Couldn't save the exercise. Try again.")
    } finally {
      setLoading(false)
    }
  }

  const handleCancel = () => {
    setName('')
    setError(null)
    setValidationError(null)
    onCancel()
  }

  return (
    <form onSubmit={handleSubmit} className="form">
      <h1>{exercise ? 'Edit exercise' : 'New exercise'}</h1>

      <div className="form-group">
        <label htmlFor="exercise-name">Name</label>
        <input
          id="exercise-name"
          className="field"
          type="text"
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="Bench press"
          disabled={loading}
          autoFocus
        />
      </div>

      {(validationError || error) && (
        <p className="error-message" role="alert">{validationError || error}</p>
      )}

      <div className="form-actions">
        <button type="submit" className="btn btn-primary" disabled={loading}>
          {loading ? 'Saving…' : 'Save exercise'}
        </button>
        <button type="button" className="btn" onClick={handleCancel} disabled={loading}>
          Cancel
        </button>
        {exercise && (
          <button type="button" className="btn btn-text danger" onClick={() => onDelete(exercise)} disabled={loading}>
            Delete
          </button>
        )}
      </div>
    </form>
  )
}

export default ExerciseForm
