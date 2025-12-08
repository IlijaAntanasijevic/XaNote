import './DeleteConfirmation.css'

const DeleteConfirmation = ({ exercise, onConfirm, onCancel, loading }) => {
  return (
    <div className="modal-overlay" onClick={onCancel}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        <h2>Delete Exercise</h2>
        <p>
          Are you sure you want to delete <strong>{exercise.name}</strong>?
        </p>
        <p className="warning-text">
          This will remove the exercise from your library, but historical workout data will be preserved.
        </p>
        
        <div className="modal-actions">
          <button 
            className="btn-confirm-delete" 
            onClick={onConfirm}
            disabled={loading}
          >
            {loading ? 'Deleting...' : 'Delete'}
          </button>
          <button 
            className="btn-cancel-delete" 
            onClick={onCancel}
            disabled={loading}
          >
            Cancel
          </button>
        </div>
      </div>
    </div>
  )
}

export default DeleteConfirmation
