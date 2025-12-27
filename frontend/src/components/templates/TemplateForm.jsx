import { useState, useEffect } from 'react'
import templateService from '../../services/templateService'
import TemplateExerciseSelector from './TemplateExerciseSelector'
import './TemplateForm.css'

const TemplateForm = ({ template, onSuccess, onCancel }) => {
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
            setError('Template data loading failed! Give it another rep!')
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
      setValidationError('Your workout template needs a name! What\'s this routine called?')
      return false
    }
    
    if (name.trim().length < 2) {
      setValidationError('Template name too short! Give it at least 2 characters!')
      return false
    }
    
    if (name.trim().length > 100) {
      setValidationError('Template name too long! Keep it under 100 characters!')
      return false
    }

    if (selectedExercises.length === 0) {
      setValidationError('Empty workout? Add at least one exercise to get started!')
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
      setError('Template save failed! The weights slipped — try lifting it again!')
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

  return (
    <div className="template-form-container">
      <h2>{template ? 'Edit Template' : 'Create New Template'}</h2>
      
      {loadingTemplate ? (
        <div className="loading-container">Loading template data...</div>
      ) : (
        <form onSubmit={handleSubmit} className="template-form">
          <div className="form-group">
            <label htmlFor="template-name">Template Name</label>
            <input
              id="template-name"
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="e.g., Push Day, Pull Day, Leg Day"
              disabled={loading}
              autoFocus
            />
          </div>

          <div className="form-group">
            <label>Exercises</label>
            <TemplateExerciseSelector
              selectedExercises={selectedExercises}
              onExercisesChange={setSelectedExercises}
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
              {loading ? 'Saving...' : (template ? 'Update Template' : 'Create Template')}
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
      )}
    </div>
  )
}

export default TemplateForm
