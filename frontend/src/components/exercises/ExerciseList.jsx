import { useState, useEffect } from 'react'
import exerciseService from '../../services/exerciseService'

const ExerciseList = ({ onEdit, searchQuery }) => {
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
    return <p className="state">Loading…</p>
  }

  if (error) {
    return <p className="error-message">{error}</p>
  }

  if (exercises.length === 0) {
    return (
      <p className="state">
        {searchQuery
          ? 'No exercise matches your search.'
          : 'Add the exercises you train, then combine them into templates.'}
      </p>
    )
  }

  return (
    <ul className="list cards">
      {exercises.map((exercise) => (
        <li key={exercise.id}>
          <button className="list-row" onClick={() => onEdit(exercise)}>
            <span>{exercise.name}</span>
            <span className="muted">Edit</span>
          </button>
        </li>
      ))}
    </ul>
  )
}

export default ExerciseList
