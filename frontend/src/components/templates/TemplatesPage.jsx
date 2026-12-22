import { useState } from 'react'
import TemplateList from './TemplateList'
import TemplateForm from './TemplateForm'
import DeleteTemplateConfirmation from './DeleteTemplateConfirmation'
import templateService from '../../services/templateService'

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
      handleFormSuccess()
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
    <>
      {showForm ? (
        <TemplateForm
          template={editingTemplate}
          onSuccess={handleFormSuccess}
          onCancel={handleFormCancel}
          onDelete={handleDeleteClick}
        />
      ) : (
        <>
          <div className="page-header">
            <h1>Templates</h1>
            <button className="btn" onClick={handleCreateNew}>New template</button>
          </div>
          <TemplateList refreshKey={refreshKey} onEdit={handleEdit} />
        </>
      )}

      {deletingTemplate && (
        <DeleteTemplateConfirmation
          template={deletingTemplate}
          onConfirm={handleDeleteConfirm}
          onCancel={handleDeleteCancel}
          loading={deleteLoading}
        />
      )}

      {deleteError && <p className="error-message" role="alert">{deleteError}</p>}
    </>
  )
}

export default TemplatesPage
