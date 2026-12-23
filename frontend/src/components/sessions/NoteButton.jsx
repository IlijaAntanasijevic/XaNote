import { useId, useState } from 'react'

/**
 * Icon that opens a note. It is filled when there is one, and has a dot when there is one from last time.
 * onSave gets the text and must reject when saving fails, so the text stays open
 */
const NoteButton = ({ subject, note, lastNote, onSave }) => {
  const id = useId()
  const [text, setText] = useState(null) // null while closed
  const [saving, setSaving] = useState(false)

  const handleSave = async () => {
    try {
      setSaving(true)
      await onSave(text)
      setText(null)
    } catch (err) {
      // The API client shows the error
      console.error('Failed to save note:', err)
    } finally {
      setSaving(false)
    }
  }

  return (
    <>
      <button
        type="button"
        className={`note-button ${note ? 'has-note' : ''}`}
        onClick={() => setText(note ?? '')}
        aria-label={`${note ? 'Edit' : 'Add'} note for ${subject}${lastNote ? ', has a note from last time' : ''}`}
      >
        <svg viewBox="0 0 24 24" aria-hidden="true">
          <path d="M5 4h14v10l-5 5H5z" />
          <path className="lines" d="M8.5 9h7M8.5 13h4" />
        </svg>
        {lastNote && <span className="note-dot" />}
      </button>

      {/* A tap outside does not close it, that would lose the text */}
      {text !== null && (
        <div className="modal-overlay">
          <div className="modal-content" role="dialog" aria-modal="true" aria-labelledby={id}>
            <h2 id={id}>Note for {subject}</h2>
            {lastNote && (
              <div className="last-note">
                <span className="muted">Last time</span>
                <p className="note">{lastNote}</p>
              </div>
            )}
            <textarea
              className="field note-field"
              aria-labelledby={id}
              value={text}
              onChange={(e) => setText(e.target.value)}
              maxLength={1000}
              disabled={saving}
              autoFocus
            />
            <div className="modal-actions">
              <button type="button" className="btn btn-primary" onClick={handleSave} disabled={saving}>
                {saving ? 'Saving…' : 'Save'}
              </button>
              <button type="button" className="btn" onClick={() => setText(null)} disabled={saving}>Cancel</button>
            </div>
          </div>
        </div>
      )}
    </>
  )
}

export default NoteButton
