import { useState, useEffect } from 'react'
import './SetEntry.css'

const SetEntry = ({ 
  set, 
  setNumber, 
  previousSet, 
  onSave, 
  onDelete, 
  isNew = false
}) => {
  const [weight, setWeight] = useState('')
  const [reps, setReps] = useState('')
  const [isEditing, setIsEditing] = useState(isNew)
  const [isSaving, setIsSaving] = useState(false)

  useEffect(() => {
    if (set) {
      setWeight(set.weight?.toString() || '')
      setReps(set.reps?.toString() || '')
      setIsEditing(false)
    } else if (previousSet) {
      // Auto-populate with previous set values
      setWeight(previousSet.weight?.toString() || '')
      setReps(previousSet.reps?.toString() || '')
      setIsEditing(true)
    }
  }, [set, previousSet])

  const handleSave = async () => {
    if (!weight || !reps) {
      return
    }

    try {
      setIsSaving(true)
      
      await onSave({
        weight: parseFloat(weight),
        reps: parseInt(reps, 10),
        set_number: setNumber
      })
      
      setIsEditing(false)
    } catch (err) {
      console.error('Failed to save set:', err)
    } finally {
      setIsSaving(false)
    }
  }

  const handleEdit = () => {
    setIsEditing(true)
  }

  const handleCancel = () => {
    if (set) {
      setWeight(set.weight?.toString() || '')
      setReps(set.reps?.toString() || '')
      setIsEditing(false)
    }
  }

  const handleDelete = async () => {
    if (window.confirm('Delete this set?')) {
      await onDelete()
    }
  }

  const incrementWeight = (amount) => {
    const currentWeight = parseFloat(weight) || 0
    setWeight(parseFloat((currentWeight + amount).toFixed(2)).toString())
  }

  const decrementWeight = (amount) => {
    const currentWeight = parseFloat(weight) || 0
    const newWeight = Math.max(0, currentWeight - amount)
    setWeight(parseFloat(newWeight.toFixed(2)).toString())
  }

  const incrementReps = (amount) => {
    const currentReps = parseInt(reps, 10) || 0
    setReps((currentReps + amount).toString())
  }

  const decrementReps = (amount) => {
    const currentReps = parseInt(reps, 10) || 0
    const newReps = Math.max(0, currentReps - amount)
    setReps(newReps.toString())
  }

  if (isEditing) {
    return (
      <div className="set-entry editing">
        <div className="set-number">Set {setNumber}</div>
        <div className="set-inputs">
          <div className="input-group">
            <label>Weight (kg)</label>
            <div className="input-with-controls">
              <button
                type="button"
                className="btn-decrement"
                onClick={() => decrementWeight(2.5)}
                disabled={isSaving}
                aria-label="Decrease weight by 2.5kg"
              >
                -2.5
              </button>
              <input
                type="number"
                inputMode="decimal"
                step="0.5"
                value={weight}
                onChange={(e) => setWeight(e.target.value)}
                placeholder="0"
                disabled={isSaving}
              />
              <button
                type="button"
                className="btn-increment"
                onClick={() => incrementWeight(2.5)}
                disabled={isSaving}
                aria-label="Increase weight by 2.5kg"
              >
                +2.5
              </button>
            </div>
          </div>
          <div className="input-group">
            <label>Reps</label>
            <div className="input-with-controls">
              <button
                type="button"
                className="btn-decrement"
                onClick={() => decrementReps(1)}
                disabled={isSaving}
                aria-label="Decrease reps by 1"
              >
                -1
              </button>
              <input
                type="number"
                inputMode="numeric"
                value={reps}
                onChange={(e) => setReps(e.target.value)}
                placeholder="0"
                disabled={isSaving}
              />
              <button
                type="button"
                className="btn-increment"
                onClick={() => incrementReps(1)}
                disabled={isSaving}
                aria-label="Increase reps by 1"
              >
                +1
              </button>
            </div>
          </div>
        </div>
        <div className="set-actions">
          <button
            onClick={handleSave}
            disabled={!weight || !reps || isSaving}
            className="btn-save"
          >
            {isSaving ? 'Saving...' : 'Save'}
          </button>
          {!isNew && (
            <button
              onClick={handleCancel}
              disabled={isSaving}
              className="btn-cancel"
            >
              Cancel
            </button>
          )}
        </div>
      </div>
    )
  }

  return (
    <div className="set-entry">
      <div className="set-number">Set {setNumber}</div>
      <div className="set-display">
        <div className="set-value">
          <span className="value">{weight}</span>
          <span className="unit">kg</span>
        </div>
        <div className="set-separator">×</div>
        <div className="set-value">
          <span className="value">{reps}</span>
          <span className="unit">reps</span>
        </div>
      </div>
      <div className="set-actions">
        <button onClick={handleEdit} className="btn-edit">
          Edit
        </button>
        <button onClick={handleDelete} className="btn-delete">
          Delete
        </button>
      </div>
    </div>
  )
}

export default SetEntry
