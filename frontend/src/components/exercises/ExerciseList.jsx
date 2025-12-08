import { useState, useEffect } from 'react'
import exerciseService from '../../services/exerciseService'
import './ExerciseList.css'

const ExerciseList = ({ onEdit, onDelete, searchQuery }) => {
  const [exercises, setExercises] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    loadExercises()
  }, [searchQuery])

  const loadExercises = async () => {
    try {
      setLoading(true)
      setError(null)
      
      let data
      if (searchQuery && searchQuery.trim()) {
        data = await exerciseService.search(searchQuery)
      } else {
        data = await exerciseService.getAll()
      }
      
      // Sort alphabetically by name
      const sortedExercises = data.sort((a, b) => 
        a.name.localeCompare(b.name, undefined, { sensitivity: 'base' })
      )
      
      setExercises(sortedExercises)
    } catch (err) {
      setError(err.response?.data?.error?.message || 'Failed to load exercises')
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return <div className="loading-container">Loading exercises...</div>
  }

  if (error) {
    return <div className="error-message">{error}</div>
  }

  if (exercises.length === 0) {
    return (
      <div className="empty-state">
        <p>
          {searchQuery 
            ? 'No exercises found matching your search.' 
            : 'No exercises yet. Create your first exercise to get started!'}
        </p>
      </div>
    )
  }

  return (
    <div className="exercise-list">
      {exercises.map((exercise) => (
        <div key={exercise.id} className="exercise-item">
          <div className="exercise-info">
            <h3>{exercise.name}</h3>
          </div>
          <div className="exercise-actions">
            <button 
              className="btn-edit" 
              onClick={() => onEdit(exercise)}
              aria-label={`Edit ${exercise.name}`}
            >
              Edit
            </button>
            <button 
              className="btn-delete" 
              onClick={() => onDelete(exercise)}
              aria-label={`Delete ${exercise.name}`}
            >
              Delete
            </button>
          </div>
        </div>
      ))}
    </div>
  )
}

export default ExerciseList
