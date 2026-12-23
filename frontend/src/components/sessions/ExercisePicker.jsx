import { useEffect, useId, useState } from 'react'
import exerciseService from '../../services/exerciseService'

/**
 * Dialog that picks an exercise to add to a workout, or to replace one with.
 * places are the exercises of the workout as {id, name}; without them it does not ask for a place.
 * onPick gets the exercise ID and the place, and must reject when saving fails, so the dialog stays open
 */
const ExercisePicker = ({ title, usedIds, places = [], defaultPlace, onPick, onClose }) => {
  const id = useId()
  const [exercises, setExercises] = useState(null) // null until they load
  const [failed, setFailed] = useState(false)
  const [search, setSearch] = useState('')
  const [place, setPlace] = useState(defaultPlace)
  const [saving, setSaving] = useState(false)

  const load = async () => {
    try {
      setFailed(false)
      setExercises(await exerciseService.getAll())
    } catch (err) {
      console.error('Failed to load exercises:', err)
      setFailed(true)
    }
  }

  useEffect(() => {
    load()
  }, [])

  // The API client shows the error
  const save = async (request) => {
    try {
      setSaving(true)
      await request()
      onClose()
    } catch (err) {
      console.error('Failed to change exercises:', err)
      setSaving(false)
    }
  }

  const name = search.trim()
  const sameName = exercises?.find(e => e.name.toLowerCase() === name.toLowerCase())
  const found = (exercises || []).filter(e =>
    !usedIds.includes(e.id) && e.name.toLowerCase().includes(name.toLowerCase())
  )
  const canCreate = exercises && name.length >= 2 && !sameName

  const handleCreate = () => save(async () => {
    const created = await exerciseService.create({ name })
    // Listed from now on, so when adding it fails the next try does not create it again
    setExercises(prev => [...prev, created])
    await onPick(created.id, place)
  })

  return (
    <div className="modal-overlay" onClick={() => !saving && onClose()}>
      <div className="modal-content" role="dialog" aria-modal="true" aria-labelledby={id} onClick={(e) => e.stopPropagation()}>
        <h2 id={id}>{title}</h2>

        {places.length > 0 && (
          <div className="form-group">
            <label htmlFor={`${id}-place`}>Add after</label>
            <select
              id={`${id}-place`}
              className="field"
              value={place}
              onChange={(e) => setPlace(e.target.value)}
              disabled={saving}
            >
              {places.map(p => <option key={p.id} value={p.id}>{p.name}</option>)}
            </select>
          </div>
        )}

        <input
          type="search"
          className="field picker-search"
          placeholder="Search or create"
          aria-label="Search or create an exercise"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          maxLength={100}
          disabled={saving}
        />

        <div className="picker-results">
          {failed ? (
            <>
              <p>Couldn&apos;t load your exercises.</p>
              <button type="button" className="btn btn-text" onClick={load}>Try again</button>
            </>
          ) : !exercises ? (
            <p>Loading…</p>
          ) : (
            <>
              <ul className="list">
                {found.map(exercise => (
                  <li key={exercise.id}>
                    <button
                      type="button"
                      className="list-row"
                      onClick={() => save(() => onPick(exercise.id, place))}
                      disabled={saving}
                    >
                      {exercise.name}
                    </button>
                  </li>
                ))}
                {canCreate && (
                  <li>
                    <button type="button" className="list-row" onClick={handleCreate} disabled={saving}>
                      <span>Create &quot;{name}&quot;</span>
                    </button>
                  </li>
                )}
              </ul>
              {found.length === 0 && !canCreate && (
                <p>{sameName ? `${sameName.name} is already in this workout.` : 'No other exercises. Type a name to create one.'}</p>
              )}
            </>
          )}
        </div>

        <div className="modal-actions">
          <button type="button" className="btn" onClick={onClose} disabled={saving}>
            {saving ? 'Saving…' : 'Cancel'}
          </button>
        </div>
      </div>
    </div>
  )
}

export default ExercisePicker
