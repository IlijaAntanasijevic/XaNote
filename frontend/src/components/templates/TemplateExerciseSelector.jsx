import { useState, useEffect } from 'react'
import exerciseService from '../../services/exerciseService'
import './TemplateExerciseSelector.css'

const TemplateExerciseSelector = ({ selectedExercises, onExercisesChange }) => {
  const [availableExercises, setAvailableExercises] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [draggedItem, setDraggedItem] = useState(null)
  const [draggedFromList, setDraggedFromList] = useState(null)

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

  // Drag and Drop handlers
  const handleDragStart = (e, exercise, fromList) => {
    setDraggedItem(exercise)
    setDraggedFromList(fromList)
    e.dataTransfer.effectAllowed = 'move'
  }

  const handleDragOver = (e) => {
    e.preventDefault()
    e.dataTransfer.dropEffect = 'move'
  }

  const handleDropOnAvailable = (e) => {
    e.preventDefault()
    if (draggedItem && draggedFromList === 'selected') {
      handleRemoveExercise(draggedItem.id)
    }
    setDraggedItem(null)
    setDraggedFromList(null)
  }

  const handleDropOnSelected = (e, targetIndex = null) => {
    e.preventDefault()
    e.stopPropagation()
    if (!draggedItem) return

    if (draggedFromList === 'available') {
      // Adding from available to selected
      handleAddExercise(draggedItem)
    } else if (draggedFromList === 'selected' && targetIndex !== null) {
      // Reordering within selected (only when dropped on specific item)
      const currentIndex = selectedExercises.findIndex(ex => ex.id === draggedItem.id)
      if (currentIndex !== -1 && currentIndex !== targetIndex) {
        const newExercises = [...selectedExercises]
        newExercises.splice(currentIndex, 1)
        newExercises.splice(targetIndex, 0, draggedItem)
        onExercisesChange(newExercises)
      }
    }
    setDraggedItem(null)
    setDraggedFromList(null)
  }

  const handleDropOnSelectedContainer = (e) => {
    e.preventDefault()
    if (!draggedItem) return

    if (draggedFromList === 'available') {
      // Adding from available to selected (dropped on empty area)
      handleAddExercise(draggedItem)
    }
    setDraggedItem(null)
    setDraggedFromList(null)
  }

  const handleDragEnd = () => {
    setDraggedItem(null)
    setDraggedFromList(null)
  }

  const filteredExercises = availableExercises.filter(exercise => 
    !selectedExercises.find(e => e.id === exercise.id)
  )

  if (loading) {
    return <div className="loading-container">Loading exercises...</div>
  }

  if (error) {
    return <div className="error-message">{error}</div>
  }

  return (
    <div className="exercise-selector">
      <div className="selector-section">
        <h3>Available Exercises</h3>
        <div 
          className="available-exercises"
          onDragOver={handleDragOver}
          onDrop={handleDropOnAvailable}
        >
          {filteredExercises.length === 0 ? (
            <p className="empty-message">All exercises have been added</p>
          ) : (
            filteredExercises.map(exercise => (
              <div 
                key={exercise.id} 
                className={`exercise-option ${draggedItem?.id === exercise.id ? 'dragging' : ''}`}
                draggable
                onDragStart={(e) => handleDragStart(e, exercise, 'available')}
                onDragEnd={handleDragEnd}
              >
                <span className="drag-handle">⋮⋮</span>
                <span>{exercise.name}</span>
                <button
                  type="button"
                  onClick={() => handleAddExercise(exercise)}
                  className="btn-add"
                  aria-label={`Add ${exercise.name}`}
                >
                  +
                </button>
              </div>
            ))
          )}
        </div>
      </div>

      <div className="selector-section">
        <h3>Selected Exercises ({selectedExercises.length})</h3>
        <div 
          className="selected-exercises"
          onDragOver={handleDragOver}
          onDrop={handleDropOnSelectedContainer}
        >
          {selectedExercises.length === 0 ? (
            <p className="empty-message">Drag exercises here to add them</p>
          ) : (
            selectedExercises.map((exercise, index) => (
              <div 
                key={exercise.id} 
                className={`selected-exercise ${draggedItem?.id === exercise.id ? 'dragging' : ''}`}
                draggable
                onDragStart={(e) => handleDragStart(e, exercise, 'selected')}
                onDragOver={handleDragOver}
                onDrop={(e) => handleDropOnSelected(e, index)}
                onDragEnd={handleDragEnd}
              >
                <span className="drag-handle">⋮⋮</span>
                <span className="exercise-number">{index + 1}.</span>
                <span className="exercise-name">{exercise.name}</span>
                <div className="exercise-controls">
                  <button
                    type="button"
                    onClick={() => handleMoveUp(index)}
                    disabled={index === 0}
                    className="btn-move"
                    aria-label="Move up"
                  >
                    ↑
                  </button>
                  <button
                    type="button"
                    onClick={() => handleMoveDown(index)}
                    disabled={index === selectedExercises.length - 1}
                    className="btn-move"
                    aria-label="Move down"
                  >
                    ↓
                  </button>
                  <button
                    type="button"
                    onClick={() => handleRemoveExercise(exercise.id)}
                    className="btn-remove"
                    aria-label={`Remove ${exercise.name}`}
                  >
                    ×
                  </button>
                </div>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  )
}

export default TemplateExerciseSelector
