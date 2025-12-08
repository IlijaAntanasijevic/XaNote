import { useState, useEffect } from 'react'
import SetEntry from './SetEntry'
import ProgressionIndicator from './ProgressionIndicator'
import sessionService from '../../services/sessionService'
import './ExerciseCard.css'

const ExerciseCard = ({ 
  sessionExercise, 
  sessionId, 
  previousData,
  onSetsUpdated 
}) => {
  const [sets, setSets] = useState([])
  const [isAddingSet, setIsAddingSet] = useState(false)
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    if (sessionExercise.sets) {
      setSets(sessionExercise.sets)
    }
  }, [sessionExercise.sets])

  const handleAddSet = () => {
    setIsAddingSet(true)
  }

  const handleSaveNewSet = async (setData) => {
    try {
      setLoading(true)
      const newSet = await sessionService.addSet(sessionId, {
        session_exercise_id: sessionExercise.id,
        ...setData
      })
      
      setSets([...sets, newSet])
      setIsAddingSet(false)
      
      if (onSetsUpdated) {
        onSetsUpdated()
      }
    } catch (err) {
      console.error('Failed to add set:', err)
      throw err
    } finally {
      setLoading(false)
    }
  }

  const handleUpdateSet = async (setId, setData) => {
    try {
      setLoading(true)
      const updatedSet = await sessionService.updateSet(sessionId, setId, setData)
      
      setSets(sets.map(s => s.id === setId ? updatedSet : s))
      
      if (onSetsUpdated) {
        onSetsUpdated()
      }
    } catch (err) {
      console.error('Failed to update set:', err)
      throw err
    } finally {
      setLoading(false)
    }
  }

  const handleDeleteSet = async (setId) => {
    try {
      setLoading(true)
      await sessionService.deleteSet(sessionId, setId)
      
      setSets(sets.filter(s => s.id !== setId))
      
      if (onSetsUpdated) {
        onSetsUpdated()
      }
    } catch (err) {
      console.error('Failed to delete set:', err)
    } finally {
      setLoading(false)
    }
  }

  const getPreviousSetForNumber = (setNumber) => {
    if (!previousData?.sets) return null
    return previousData.sets.find(s => s.set_number === setNumber) || 
           previousData.sets[previousData.sets.length - 1]
  }

  return (
    <div className="exercise-card">
      <div className="exercise-header">
        <h3>{sessionExercise.exercises?.name || sessionExercise.exercise?.name || 'Exercise'}</h3>
      </div>

      <ProgressionIndicator show={sessionExercise.needs_progression} />

      {previousData && previousData.sets && previousData.sets.length > 0 && (
        <div className="previous-data">
          <div className="previous-label">Previous session:</div>
          <div className="previous-sets">
            {previousData.sets.map((set, idx) => (
              <span key={idx} className="previous-set">
                {set.weight}kg × {set.reps}
              </span>
            ))}
          </div>
        </div>
      )}

      <div className="sets-container">
        {sets.map((set, index) => (
          <SetEntry
            key={set.id}
            set={set}
            setNumber={index + 1}
            previousSet={getPreviousSetForNumber(index + 1)}
            onSave={(data) => handleUpdateSet(set.id, data)}
            onDelete={() => handleDeleteSet(set.id)}
          />
        ))}

        {isAddingSet && (
          <SetEntry
            setNumber={sets.length + 1}
            previousSet={sets.length > 0 ? sets[sets.length - 1] : getPreviousSetForNumber(1)}
            onSave={handleSaveNewSet}
            isNew={true}
          />
        )}
      </div>

      {!isAddingSet && (
        <button
          onClick={handleAddSet}
          disabled={loading}
          className="btn-add-set"
        >
          + Add Set
        </button>
      )}
    </div>
  )
}

export default ExerciseCard
