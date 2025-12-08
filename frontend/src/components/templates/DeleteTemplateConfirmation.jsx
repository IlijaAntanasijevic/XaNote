import './DeleteTemplateConfirmation.css'

const DeleteTemplateConfirmation = ({ template, onConfirm, onCancel, loading }) => {
  return (
    <div className="modal-overlay">
      <div className="modal-content">
        <h2>Delete Template</h2>
        <p>
          Are you sure you want to delete <strong>{template.name}</strong>?
        </p>
        <p className="warning-text">
          This will remove the template but preserve any workout sessions created from it.
        </p>
        <div className="modal-actions">
          <button 
            onClick={onConfirm} 
            className="btn-confirm-delete"
            disabled={loading}
          >
            {loading ? 'Deleting...' : 'Delete Template'}
          </button>
          <button 
            onClick={onCancel} 
            className="btn-cancel-delete"
            disabled={loading}
          >
            Cancel
          </button>
        </div>
      </div>
    </div>
  )
}

export default DeleteTemplateConfirmation
