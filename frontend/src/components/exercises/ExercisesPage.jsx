import { useState } from 'react'
import ExerciseSearch from './ExerciseSearch'
import ExerciseList from './ExerciseList'
import ExerciseForm from './ExerciseForm'
import DeleteConfirmation from './DeleteConfirmation'
import exerciseService from '../../services/exerciseService'
import './ExercisesPage.css'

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
      setRefreshKey(prev => prev + 1) // Trigger list refresh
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

  const handleSearch = (query) => {
    setSearchQuery(query)
  }

  return (
    <div className="page-container">
      <div className="page-header">
        <h1>Exercise Library</h1>
        <button className="btn-create" onClick={handleCreateNew}>
          + Create Exercise
        </button>
      </div>

      {showForm && (
        <ExerciseForm
          exercise={editingExercise}
          onSuccess={handleFormSuccess}
          onCancel={handleFormCancel}
        />
      )}

      <ExerciseSearch onSearch={handleSearch} />

      <ExerciseList
        key={refreshKey}
        searchQuery={searchQuery}
        onEdit={handleEdit}
        onDelete={handleDeleteClick}
      />

      {deletingExercise && (
        <DeleteConfirmation
          exercise={deletingExercise}
          onConfirm={handleDeleteConfirm}
          onCancel={handleDeleteCancel}
          loading={deleteLoading}
        />
      )}

      {deleteError && (
        <div className="error-message">{deleteError}</div>
      )}
    </div>
  )
}

export default ExercisesPage
