import { useState } from 'react'

/**
 * Content of the finish dialog that saves the exercises of a workout to a template.
 * onUpdate and onCreate must reject when saving fails, so the user can try again
 */
const SaveTemplate = ({ templateName, onUpdate, onCreate, onBack }) => {
  const [name, setName] = useState(null) // null until a new template is chosen
  const [saving, setSaving] = useState(false)

  // The API client shows the error
  const save = async (request) => {
    try {
      setSaving(true)
      await request()
      onBack()
    } catch (err) {
      console.error('Failed to save template:', err)
      setSaving(false)
    }
  }

  if (name === null) {
    return (
      <>
        <h2 id="end-title">Save to a template</h2>
        <div className="modal-actions">
          <button className="btn" onClick={() => save(onUpdate)} disabled={saving}>
            {saving ? 'Saving…' : `Update ${templateName}`}
          </button>
          <button className="btn" onClick={() => setName('')} disabled={saving}>Save as new template</button>
          <button className="btn btn-text" onClick={onBack} disabled={saving}>Back</button>
        </div>
      </>
    )
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    save(() => onCreate(name.trim()))
  }

  return (
    <form onSubmit={handleSubmit}>
      <h2 id="end-title">New template</h2>
      <div className="form-group">
        <label htmlFor="new-template-name">Name</label>
        <input
          id="new-template-name"
          className="field"
          type="text"
          value={name}
          onChange={(e) => setName(e.target.value)}
          maxLength={100}
          disabled={saving}
          autoFocus
        />
      </div>
      <div className="modal-actions">
        <button type="submit" className="btn btn-primary" disabled={saving || name.trim().length < 2}>
          {saving ? 'Saving…' : 'Save template'}
        </button>
        <button type="button" className="btn btn-text" onClick={() => setName(null)} disabled={saving}>Back</button>
      </div>
    </form>
  )
}

export default SaveTemplate
