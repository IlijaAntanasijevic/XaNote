const DeleteTemplateConfirmation = ({ template, onConfirm, onCancel, loading }) => {
  return (
    <div className="modal-overlay" onClick={onCancel}>
      <div className="modal-content" role="dialog" aria-modal="true" aria-labelledby="delete-title" onClick={(e) => e.stopPropagation()}>
        <h2 id="delete-title">Delete {template.name}?</h2>
        <p>Workouts you did with this template stay in your history.</p>
        <div className="modal-actions">
          <button className="btn" onClick={onCancel} disabled={loading}>
            Keep template
          </button>
          <button className="btn btn-text danger" onClick={onConfirm} disabled={loading}>
            {loading ? 'Deleting…' : 'Delete template'}
          </button>
        </div>
      </div>
    </div>
  )
}

export default DeleteTemplateConfirmation
