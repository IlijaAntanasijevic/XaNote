import { useState } from 'react'
import SetEntry from './SetEntry'
import sessionService from '../../services/sessionService'
import { toast } from '../../utils/toast'
import './ExerciseCard.css'

const ExerciseCard = ({ 
  sessionExercise, 
  sessionId, 
  previousData
}) => {
  // The API returns exercise_sets without a guaranteed order
  const [sets, setSets] = useState(() =>
    [...(sessionExercise.exercise_sets || [])].sort((a, b) => a.set_number - b.set_number)
  )
  const [isAddingSet, setIsAddingSet] = useState(false)
  const [loading, setLoading] = useState(false)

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
      
      setSets(prev => [...prev, newSet])
      setIsAddingSet(false)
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
      
      setSets(prev => prev.map(s => s.id === setId ? updatedSet : s))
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
      
      setSets(prev => prev.filter(s => s.id !== setId))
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

      {previousData && previousData.sets && previousData.sets.length > 0 && (
        <div className="previous-data">
          <div className="previous-label">
            Previous session:
          </div>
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
            onCancel={() => setIsAddingSet(false)}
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
