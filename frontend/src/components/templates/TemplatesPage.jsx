import { useState } from 'react'
import TemplateList from './TemplateList'
import TemplateForm from './TemplateForm'
import DeleteTemplateConfirmation from './DeleteTemplateConfirmation'
import templateService from '../../services/templateService'
import './TemplatesPage.css'

const TemplatesPage = () => {
  const [showForm, setShowForm] = useState(false)
  const [editingTemplate, setEditingTemplate] = useState(null)
  const [deletingTemplate, setDeletingTemplate] = useState(null)
  const [refreshKey, setRefreshKey] = useState(0)
  const [deleteLoading, setDeleteLoading] = useState(false)
  const [deleteError, setDeleteError] = useState(null)

  const handleCreateNew = () => {
    setEditingTemplate(null)
    setShowForm(true)
  }

  const handleEdit = (template) => {
    setEditingTemplate(template)
    setShowForm(true)
  }

  const handleFormSuccess = () => {
    setShowForm(false)
    setEditingTemplate(null)
    setRefreshKey(prev => prev + 1) // Trigger list refresh
  }

  const handleFormCancel = () => {
    setShowForm(false)
    setEditingTemplate(null)
  }

  const handleDeleteClick = (template) => {
    setDeletingTemplate(template)
    setDeleteError(null)
  }

  const handleDeleteConfirm = async () => {
    try {
      setDeleteLoading(true)
      setDeleteError(null)
      await templateService.delete(deletingTemplate.id)
      setDeletingTemplate(null)
      setRefreshKey(prev => prev + 1) // Trigger list refresh
    } catch (err) {
      setDeleteError(err.response?.data?.error?.message || 'Failed to delete template')
    } finally {
      setDeleteLoading(false)
    }
  }

  const handleDeleteCancel = () => {
    setDeletingTemplate(null)
    setDeleteError(null)
  }

  return (
    <div className="page-container">
      <div className="page-header">
        <h1>Workout Templates</h1>
        <button className="btn-create" onClick={handleCreateNew}>
          + Create Template
        </button>
      </div>

      {showForm && (
        <TemplateForm
          template={editingTemplate}
          onSuccess={handleFormSuccess}
          onCancel={handleFormCancel}
        />
      )}

      {!showForm && (
        <TemplateList
          refreshKey={refreshKey}
          onEdit={handleEdit}
          onDelete={handleDeleteClick}
        />
      )}

      {deletingTemplate && (
        <DeleteTemplateConfirmation
          template={deletingTemplate}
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

export default TemplatesPage
