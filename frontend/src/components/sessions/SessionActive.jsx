import { useState, useRef } from 'react'
import { useLocalStorage } from '../../hooks/useLocalStorage'
import sessionService from '../../services/sessionService'
import templateService from '../../services/templateService'
import { sameExercises } from '../../utils/sameExercises'
import { suggestSet } from '../../utils/suggestSet'
import { formatElapsed, formatSets } from '../../utils/formatters'
import ElapsedTime from './ElapsedTime'
import ExercisePicker from './ExercisePicker'
import NoteButton from './NoteButton'
import NumberStepper from './NumberStepper'
import RestScreen from './RestScreen'
import SaveTemplate from './SaveTemplate'
import './SessionActive.css'

// The API returns exercise_sets without a guaranteed order
const orderedSets = (exercise) =>
  [...(exercise.exercise_sets || [])].sort((a, b) => a.set_number - b.set_number)

const SessionActive = ({ session, onSessionEnded }) => {
  const [exercises, setExercises] = useState(session.exercises || [])
  const [setsByExercise, setSetsByExercise] = useState(() =>
    Object.fromEntries(exercises.map(e => [e.id, orderedSets(e)]))
  )
  // Reopening a workout continues at the last exercise that has a set
  const [currentId, setCurrentId] = useState(() =>
    exercises[exercises.findLastIndex(e => e.exercise_sets?.length > 0)]?.id
  )
  const [draft, setDraft] = useState({}) // Only what the user changed; the rest is suggested
  const [editingSet, setEditingSet] = useState(null)
  const [notes, setNotes] = useState(() => // By the ID of the workout or of the exercise in it
    Object.fromEntries([session, ...exercises].map(item => [item.id, item.notes]))
  )
  const [saving, setSaving] = useState(false)
  const [dialog, setDialog] = useState(null) // null, 'finish', 'template' or 'discard'
  const [ending, setEnding] = useState(false)
  const [picker, setPicker] = useState(null) // null, 'add' or 'replace'
  const [template, setTemplate] = useState({
    id: session.template_id,
    name: session.template_name,
    exerciseIds: session.template_exercise_ids, // Missing when the template was deleted
  })
  const [rest, setRest] = useLocalStorage('rest', null) // Kept, so a reload does not reopen a hidden or finished rest
  const createdTemplate = useRef(null) // Created, but the workout is not moved to it yet

  const exerciseName = (exercise) => exercise.exercises?.name || exercise.exercise?.name || 'Exercise'

  const currentIndex = Math.max(0, exercises.findIndex(e => e.id === currentId))
  const current = exercises[currentIndex]
  const next = exercises[currentIndex + 1]
  const sets = current ? setsByExercise[current.id] : []
  const lastSets = current?.last_sets || []

  const suggested = editingSet
    ? { weight: String(editingSet.weight), reps: String(editingSet.reps) }
    : suggestSet(sets, lastSets)
  const weight = draft.weight ?? suggested.weight
  const reps = draft.reps ?? suggested.reps

  const setNumber = editingSet ? sets.findIndex(s => s.id === editingSet.id) + 1 : sets.length + 1
  const exerciseDone = !editingSet && next && lastSets.length > 0 && sets.length >= lastSets.length

  // Rest lasts since the newest set of the workout, correcting a set does not restart it
  const restSince = Object.values(setsByExercise).flat().map(s => s.created_at)
    .reduce((latest, time) => !latest || new Date(time) > new Date(latest) ? time : latest, null)
  const restView = !restSince ? 'done' : rest?.sessionId === session.id ? rest.view : 'open' // Or 'hidden'
  const setRestView = (view) => setRest({ sessionId: session.id, view })

  const upcoming = exerciseDone ? next : current
  const upcomingSets = upcoming ? setsByExercise[upcoming.id] : []
  const upcomingSet = exerciseDone ? suggestSet(upcomingSets, next.last_sets || []) : { weight, reps }

  const updateSets = (exerciseId, change) =>
    setSetsByExercise(prev => ({ ...prev, [exerciseId]: change(prev[exerciseId]) }))

  const resetEntry = () => {
    setDraft({})
    setEditingSet(null)
  }

  const goToExercise = (exercise) => {
    setCurrentId(exercise.id)
    resetEntry()
    window.scrollTo(0, 0)
  }

  const startNextSet = () => {
    setRestView('done')
    if (exerciseDone) goToExercise(next)
  }

  const handleEditSet = (set) => {
    setDraft({})
    setEditingSet(editingSet?.id === set.id ? null : set)
  }

  // Inputs stay as they are when saving fails, the API client shows the error
  const save = async (request) => {
    try {
      setSaving(true)
      await request()
      resetEntry()
    } catch (err) {
      console.error('Failed to save set:', err)
    } finally {
      setSaving(false)
    }
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    const exerciseId = current.id
    // An empty weight shows as 0, which is right for bodyweight exercises
    const data = { weight: parseFloat(weight) || 0, reps: parseInt(reps, 10), set_number: setNumber }

    save(async () => {
      if (editingSet) {
        const updated = await sessionService.updateSet(session.id, editingSet.id, data)
        updateSets(exerciseId, prev => prev.map(s => s.id === updated.id ? updated : s))
      } else {
        const added = await sessionService.addSet(session.id, { session_exercise_id: exerciseId, ...data })
        updateSets(exerciseId, prev => [...prev, added])
        setRestView('open')
      }
    })
  }

  const handleDeleteSet = () => {
    const exerciseId = current.id
    save(async () => {
      await sessionService.deleteSet(session.id, editingSet.id)
      updateSets(exerciseId, prev => prev.filter(s => s.id !== editingSet.id))
    })
  }

  const saveNote = async (id, text) => {
    const data = { notes: text }
    const saved = id === session.id
      ? await sessionService.update(id, data)
      : await sessionService.updateExercise(session.id, id, data)
    setNotes(prev => ({ ...prev, [id]: saved.notes }))
  }

  // Only the one exercise changes, the sets of the others are not touched
  const addExercise = async (exerciseId, afterId) => {
    const added = await sessionService.addExercise(session.id, { exercise_id: exerciseId, after_id: afterId })
    setSetsByExercise(prev => ({ ...prev, [added.id]: orderedSets(added) }))
    setNotes(prev => ({ ...prev, [added.id]: added.notes }))
    setExercises(prev => {
      const index = prev.findIndex(e => e.id === afterId) + 1
      return [...prev.slice(0, index), added, ...prev.slice(index)]
    })
  }

  const replaceExercise = async (exerciseId) => {
    const replaced = await sessionService.updateExercise(session.id, current.id, { exercise_id: exerciseId })
    setNotes(prev => ({ ...prev, [replaced.id]: replaced.notes }))
    setExercises(prev => prev.map(e => e.id === replaced.id ? replaced : e))
    resetEntry()
  }

  const exerciseIds = exercises.map(e => e.exercise_id)
  const templateDiffers = template.exerciseIds && !sameExercises(template.exerciseIds, exerciseIds)

  const updateTemplate = async () => {
    await templateService.update(template.id, { name: template.name, exercise_ids: exerciseIds })
    setTemplate({ ...template, exerciseIds })
  }

  // The workout moves to the new template, so the history shows its name
  const createTemplate = async (name) => {
    const data = { name, exercise_ids: exerciseIds }
    // Trying again after only the second request failed must not create another one
    createdTemplate.current = createdTemplate.current
      ? await templateService.update(createdTemplate.current.id, data)
      : await templateService.create(data)
    const { id } = createdTemplate.current
    await sessionService.update(session.id, { template_id: id })
    createdTemplate.current = null
    setTemplate({ id, name, exerciseIds })
  }

  const endSession = async (request) => {
    try {
      setEnding(true)
      await request(session.id)
      onSessionEnded()
    } catch (err) {
      console.error('Failed to end session:', err)
      setEnding(false)
    }
  }

  const setCount = Object.values(setsByExercise).reduce((sum, list) => sum + list.length, 0)

  return (
    <div className="workout">
      <div className="workout-header">
        <div>
          <h2>{template.name || 'Workout'}</h2>
          <ElapsedTime since={session.started_at} className="muted" />
        </div>
        <div className="workout-actions">
          <NoteButton subject="this workout" note={notes[session.id]} onSave={text => saveNote(session.id, text)} />
          <button onClick={() => setDialog(setCount > 0 ? 'finish' : 'discard')} className="btn">Finish</button>
        </div>
      </div>

      {current ? (
        <form className="set-form" onSubmit={handleSubmit}>
          <div className="exercise-title">
            <h1>{exerciseName(current)}</h1>
            <NoteButton
              subject={exerciseName(current)}
              note={notes[current.id]}
              onSave={text => saveNote(current.id, text)}
            />
          </div>
          <div className="set-line">
            <span className="muted">Set {setNumber}</span>
            {sets.length === 0 && next && (
              <button type="button" className="btn btn-text" onClick={() => goToExercise(next)} disabled={saving}>
                Skip
              </button>
            )}
            {restView === 'hidden' && !editingSet && (
              <button type="button" className="btn btn-text" onClick={() => setRestView('open')}>
                <span>Rest <ElapsedTime since={restSince} /></span>
              </button>
            )}
          </div>

          <NumberStepper
            label="kg"
            step={2.5}
            value={weight}
            onChange={value => setDraft({ ...draft, weight: value })}
            disabled={saving}
          />
          <NumberStepper
            label="reps"
            step={1}
            value={reps}
            onChange={value => setDraft({ ...draft, reps: value })}
            disabled={saving}
          />

          <div className="set-row">
            <span className="muted">Last</span>
            <ol className="set-boxes">
              {lastSets.map((set, index) => (
                <li key={index} aria-current={index === setNumber - 1 ? 'step' : undefined}>
                  {formatSets([set])}
                </li>
              ))}
            </ol>
            {lastSets.length === 0 && (
              <span className="muted">{current.last_sets ? 'No sets last time' : 'Couldn\'t load last sets'}</span>
            )}
          </div>

          <div className="set-row">
            <span className="muted">Today</span>
            <div className="set-boxes">
              {sets.map((set, index) => (
                <button
                  key={set.id}
                  type="button"
                  onClick={() => handleEditSet(set)}
                  disabled={saving}
                  aria-pressed={editingSet?.id === set.id}
                  aria-label={`Edit set ${index + 1}, ${formatSets([set])}`}
                >
                  {formatSets([set])}
                </button>
              ))}
            </div>
          </div>

          <div className="set-actions">
            {exerciseDone && (
              <button type="button" className="btn btn-primary" onClick={() => goToExercise(next)}>
                Next: {exerciseName(next)}
              </button>
            )}
            <button
              key={exerciseDone ? 'another' : 'log'} // A new element, so it does not fade from orange next to the Next button
              type="submit"
              className={`btn ${exerciseDone ? '' : 'btn-primary'}`}
              disabled={saving || !(parseInt(reps, 10) > 0)}
            >
              {saving ? 'Saving…' : editingSet ? `Save set ${setNumber}` : exerciseDone ? 'Log another set' : 'Log set'}
            </button>
            {editingSet && (
              <>
                <button type="button" className="btn" onClick={resetEntry} disabled={saving}>Cancel</button>
                <button type="button" className="btn btn-text danger" onClick={handleDeleteSet} disabled={saving}>
                  Delete set
                </button>
              </>
            )}
            {sets.length === 0 && (
              <button type="button" className="btn btn-text" onClick={() => setPicker('replace')} disabled={saving}>
                Replace exercise
              </button>
            )}
          </div>
        </form>
      ) : (
        <p className="state">This workout has no exercises.</p>
      )}

      <ul className="list cards workout-exercises">
        {exercises.map((exercise, index) => (
          <li key={exercise.id}>
            <button
              className="list-row"
              onClick={() => goToExercise(exercise)}
              aria-current={index === currentIndex ? 'step' : undefined}
            >
              <span>{exerciseName(exercise)}</span>
              <span className="muted">{formatSets(setsByExercise[exercise.id])}</span>
            </button>
          </li>
        ))}
        <li>
          <button className="btn btn-text add-exercise" onClick={() => setPicker('add')} disabled={saving}>
            + Add exercise
          </button>
        </li>
      </ul>

      {restView === 'open' && !editingSet && (
        <RestScreen
          since={restSince}
          exerciseName={exerciseName(upcoming)}
          setNumber={upcomingSets.length + 1}
          {...upcomingSet}
          onStart={startNextSet}
          onHide={() => setRestView('hidden')}
        />
      )}

      {picker && (
        <ExercisePicker
          title={picker === 'add' ? 'Add exercise' : `Replace ${exerciseName(current)}`}
          usedIds={exerciseIds}
          places={picker === 'add' ? exercises.map(e => ({ id: e.id, name: exerciseName(e) })) : []}
          defaultPlace={current?.id}
          onPick={picker === 'add' ? addExercise : replaceExercise}
          onClose={() => setPicker(null)}
        />
      )}

      {dialog && (
        // While saving to a template a tap outside does not close it, that would lose the name
        <div className="modal-overlay" onClick={() => !ending && dialog !== 'template' && setDialog(null)}>
          <div className="modal-content" role="dialog" aria-modal="true" aria-labelledby="end-title" onClick={(e) => e.stopPropagation()}>
            {dialog === 'finish' ? (
              <>
                <h2 id="end-title">Finish workout?</h2>
                <p>{setCount} {setCount === 1 ? 'set' : 'sets'} in {formatElapsed(session.started_at)}</p>
                {templateDiffers && (
                  <>
                    <p>Exercises differ from {template.name}.</p>
                    <div className="modal-actions">
                      <button className="btn" onClick={() => setDialog('template')} disabled={ending}>Save to a template</button>
                    </div>
                  </>
                )}
                <div className="modal-actions">
                  <button className="btn btn-primary" onClick={() => endSession(sessionService.complete)} disabled={ending}>
                    {ending ? 'Saving…' : 'Finish workout'}
                  </button>
                  <button className="btn" onClick={() => setDialog(null)} disabled={ending}>Keep training</button>
                  <button className="btn btn-text danger" onClick={() => setDialog('discard')} disabled={ending}>
                    Discard workout
                  </button>
                </div>
              </>
            ) : dialog === 'template' ? (
              <SaveTemplate
                templateName={template.name}
                onUpdate={updateTemplate}
                onCreate={createTemplate}
                onBack={() => setDialog('finish')}
              />
            ) : (
              <>
                <h2 id="end-title">Discard workout?</h2>
                <p>
                  {setCount > 0
                    ? 'It won\'t appear in your history, and you won\'t be able to see the sets you logged. To keep them, finish the workout instead.'
                    : 'You haven\'t logged any sets, so it won\'t appear in your history.'}
                </p>
                <div className="modal-actions">
                  <button className="btn" onClick={() => setDialog(null)} disabled={ending}>Keep training</button>
                  <button className="btn btn-text danger" onClick={() => endSession(sessionService.cancel)} disabled={ending}>
                    {ending ? 'Discarding…' : 'Discard workout'}
                  </button>
                </div>
              </>
            )}
          </div>
        </div>
      )}
    </div>
  )
}

export default SessionActive
