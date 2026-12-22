import { useState, useEffect } from 'react'
import templateService from '../../services/templateService'
import TemplateExerciseSelector from './TemplateExerciseSelector'

const TemplateForm = ({ template, onSuccess, onCancel, onDelete }) => {
  const [name, setName] = useState('')
  const [selectedExercises, setSelectedExercises] = useState([])
  const [loading, setLoading] = useState(false)
  const [loadingTemplate, setLoadingTemplate] = useState(false)
  const [error, setError] = useState(null)
  const [validationError, setValidationError] = useState(null)

  useEffect(() => {
    const loadTemplateData = async () => {
      if (template) {
        setLoadingTemplate(true)
        setName(template.name)
        
        // Load full template with exercises if we only have basic info
        if (template.id && !template.exercises) {
          try {
            const fullTemplate = await templateService.getById(template.id)
            if (fullTemplate.exercises) {
              // Extract exercise data from template_exercises records
              const exercises = fullTemplate.exercises.map(te => te.exercises || te)
              setSelectedExercises(exercises)
            }
          } catch (err) {
            setError("Couldn't load the template. Try again.")
          }
        } else if (template.exercises) {
          // Extract exercise data from template_exercises records
          const exercises = template.exercises.map(te => te.exercises || te)
          setSelectedExercises(exercises)
        }
        setLoadingTemplate(false)
      } else {
        // Reset form when template is null (creating new template)
        setName('')
        setSelectedExercises([])
        setError(null)
        setValidationError(null)
      }
    }
    
    loadTemplateData()
  }, [template])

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

    if (selectedExercises.length === 0) {
      setValidationError('Add at least one exercise')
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
      
      const templateData = {
        name: name.trim()
      }
      
      const exerciseIds = selectedExercises.map(exercise => exercise.id)
      
      if (template) {
        await templateService.update(template.id, { ...templateData, exercise_ids: exerciseIds })
      } else {
        await templateService.create({ ...templateData, exercise_ids: exerciseIds })
      }
      
      setName('')
      setSelectedExercises([])
      onSuccess()
    } catch (err) {
      setError("Couldn't save the template. Try again.")
    } finally {
      setLoading(false)
    }
  }

  const handleCancel = () => {
    setName('')
    setSelectedExercises([])
    setError(null)
    setValidationError(null)
    onCancel()
  }

  if (loadingTemplate) {
    return <p className="state">Loading…</p>
  }

  return (
    <form onSubmit={handleSubmit} className="form">
      <h1>{template ? 'Edit template' : 'New template'}</h1>

      <div className="form-group">
        <label htmlFor="template-name">Name</label>
        <input
          id="template-name"
          className="field"
          type="text"
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="Push day"
          disabled={loading}
          autoFocus={!template}
        />
      </div>

      <TemplateExerciseSelector
        selectedExercises={selectedExercises}
        onExercisesChange={setSelectedExercises}
      />

      {(validationError || error) && (
        <p className="error-message" role="alert">{validationError || error}</p>
      )}

      <div className="form-actions sticky">
        <button type="submit" className="btn btn-primary" disabled={loading}>
          {loading ? 'Saving…' : 'Save template'}
        </button>
        <button type="button" className="btn" onClick={handleCancel} disabled={loading}>
          Cancel
        </button>
        {template && (
          <button type="button" className="btn btn-text danger" onClick={() => onDelete(template)} disabled={loading}>
            Delete
          </button>
        )}
      </div>
    </form>
  )
}

export default TemplateForm
