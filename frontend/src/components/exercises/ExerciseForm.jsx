import { useState, useEffect } from 'react'
import exerciseService from '../../services/exerciseService'
import './ExerciseForm.css'

const ExerciseForm = ({ exercise, onSuccess, onCancel }) => {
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
      setValidationError('Exercise name is required')
      return false
    }
    
    if (name.trim().length < 2) {
      setValidationError('Exercise name must be at least 2 characters')
      return false
    }
    
    if (name.trim().length > 100) {
      setValidationError('Exercise name must be less than 100 characters')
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
      setError(err.response?.data?.error?.message || 'Failed to save exercise')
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
    <div className="exercise-form-container">
      <h2>{exercise ? 'Edit Exercise' : 'Create New Exercise'}</h2>
      
      <form onSubmit={handleSubmit} className="exercise-form">
        <div className="form-group">
          <label htmlFor="exercise-name">Exercise Name</label>
          <input
            id="exercise-name"
            type="text"
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="e.g., Bench Press, Squat, Deadlift"
            disabled={loading}
            autoFocus
          />
        </div>

        {validationError && (
          <div className="error-message">{validationError}</div>
        )}

        {error && (
          <div className="error-message">{error}</div>
        )}

        <div className="form-actions">
          <button 
            type="submit" 
            className="btn-submit" 
            disabled={loading}
          >
            {loading ? 'Saving...' : (exercise ? 'Update Exercise' : 'Create Exercise')}
          </button>
          <button 
            type="button" 
            className="btn-cancel" 
            onClick={handleCancel}
            disabled={loading}
          >
            Cancel
          </button>
        </div>
      </form>
    </div>
  )
}

export default ExerciseForm
