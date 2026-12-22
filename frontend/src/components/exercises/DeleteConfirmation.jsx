const DeleteConfirmation = ({ exercise, onConfirm, onCancel, loading }) => {
  return (
    <div className="modal-overlay" onClick={onCancel}>
      <div className="modal-content" role="dialog" aria-modal="true" aria-labelledby="delete-title" onClick={(e) => e.stopPropagation()}>
        <h2 id="delete-title">Delete {exercise.name}?</h2>
        <p>This also deletes its sets from your past workouts and removes it from templates.</p>
        <div className="modal-actions">
          <button className="btn" onClick={onCancel} disabled={loading}>
            Keep exercise
          </button>
          <button className="btn btn-text danger" onClick={onConfirm} disabled={loading}>
            {loading ? 'Deleting…' : 'Delete exercise'}
          </button>
        </div>
      </div>
    </div>
  )
}

export default DeleteConfirmation
