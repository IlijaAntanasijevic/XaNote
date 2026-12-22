import { useState } from 'react'
import ExerciseSearch from './ExerciseSearch'
import ExerciseList from './ExerciseList'
import ExerciseForm from './ExerciseForm'
import DeleteConfirmation from './DeleteConfirmation'
import exerciseService from '../../services/exerciseService'

const ExercisesPage = () => {
  const [showForm, setShowForm] = useState(false)
  const [editingExercise, setEditingExercise] = useState(null)
  const [deletingExercise, setDeletingExercise] = useState(null)
  const [searchQuery, setSearchQuery] = useState('')
  const [refreshKey, setRefreshKey] = useState(0)
  const [deleteLoading, setDeleteLoading] = useState(false)
  const [deleteError, setDeleteError] = useState(null)

  const handleCreateNew = () => {
    setEditingExercise(null)
    setShowForm(true)
  }

  const handleEdit = (exercise) => {
    setEditingExercise(exercise)
    setShowForm(true)
  }

  const handleFormSuccess = () => {
    setShowForm(false)
    setEditingExercise(null)
    setRefreshKey(prev => prev + 1) // Trigger list refresh
  }

  const handleFormCancel = () => {
    setShowForm(false)
    setEditingExercise(null)
  }

  const handleDeleteClick = (exercise) => {
    setDeletingExercise(exercise)
    setDeleteError(null)
  }

  const handleDeleteConfirm = async () => {
    try {
      setDeleteLoading(true)
      setDeleteError(null)
      await exerciseService.delete(deletingExercise.id)
      setDeletingExercise(null)
      handleFormSuccess()
    } catch (err) {
      setDeleteError(err.response?.data?.error?.message || 'Failed to delete exercise')
    } finally {
      setDeleteLoading(false)
    }
  }

  const handleDeleteCancel = () => {
    setDeletingExercise(null)
    setDeleteError(null)
  }


  return (
    <>
      {showForm && (
        <ExerciseForm
          exercise={editingExercise}
          onSuccess={handleFormSuccess}
          onCancel={handleFormCancel}
          onDelete={handleDeleteClick}
        />
      )}

      {/* Hidden rather than unmounted, so the search is still there after an edit */}
      <div hidden={showForm}>
        <div className="page-header">
          <h1>Exercises</h1>
          <button className="btn" onClick={handleCreateNew}>New exercise</button>
        </div>
        <ExerciseSearch onSearch={setSearchQuery} />
        <ExerciseList
          key={refreshKey}
          searchQuery={searchQuery}
          onEdit={handleEdit}
        />
      </div>

      {deletingExercise && (
        <DeleteConfirmation
          exercise={deletingExercise}
          onConfirm={handleDeleteConfirm}
          onCancel={handleDeleteCancel}
          loading={deleteLoading}
        />
      )}

      {deleteError && <p className="error-message" role="alert">{deleteError}</p>}
    </>
  )
}

export default ExercisesPage
