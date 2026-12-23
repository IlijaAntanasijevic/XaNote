// Run with: npm test
import test from 'node:test'
import assert from 'node:assert/strict'
import { sameExercises } from './sameExercises.js'
import { suggestSet } from './suggestSet.js'
import { formatElapsed, formatSets, noSetsLabel } from './formatters.js'

const last = [
  { weight: 80, reps: 8 },
  { weight: 80, reps: 8 },
  { weight: 80, reps: 7 },
]

test('first set repeats last time', () => {
  assert.deepEqual(suggestSet([], last), { weight: '80', reps: '8' })
})

test('later sets keep today\'s weight and take reps from the same set last time', () => {
  const today = [{ weight: 82.5, reps: 8 }, { weight: 82.5, reps: 6 }]
  assert.deepEqual(suggestSet(today, last), { weight: '82.5', reps: '7' })
})

test('extra sets fall back to the final set of last time', () => {
  const today = [...last, { weight: 0, reps: 5 }]
  assert.deepEqual(suggestSet(today, last), { weight: '0', reps: '7' })
})

test('a new exercise starts empty, then repeats the previous set', () => {
  assert.deepEqual(suggestSet([], []), { weight: '', reps: '' })
  assert.deepEqual(suggestSet([{ weight: 20, reps: 12 }], []), { weight: '20', reps: '12' })
})

test('formatSets writes a repeated weight once', () => {
  assert.equal(formatSets(last), '80 × 8, 8, 7')
  assert.equal(formatSets([{ weight: '80.00', reps: 8 }, { weight: 82.5, reps: 6 }]), '80 × 8, 82.5 × 6')
  assert.equal(formatSets([]), '')
})

test('an exercise without sets is skipped only in workouts since skipping exists', () => {
  assert.equal(noSetsLabel('2026-12-22T18:00:00+00:00'), 'No sets')
  assert.equal(noSetsLabel('2026-12-24T18:00:00+00:00'), 'Skipped')
})

test('formatElapsed adds hours only after an hour and never goes below zero', () => {
  const ago = (seconds) => new Date(Date.now() - seconds * 1000).toISOString()
  assert.equal(formatElapsed(ago(92)), '1:32')
  assert.equal(formatElapsed(ago(3735)), '1:02:15')
  assert.equal(formatElapsed(ago(-30)), '0:00') // The phone's clock is behind the server's
})

test('sameExercises sees an added, removed, replaced and moved exercise', () => {
  const template = ['bench', 'row']
  assert.equal(sameExercises(template, ['bench', 'row']), true)
  assert.equal(sameExercises(template, ['bench', 'dips', 'row']), false)
  assert.equal(sameExercises(template, ['bench']), false)
  assert.equal(sameExercises(template, ['bench', 'squat']), false)
  assert.equal(sameExercises(template, ['row', 'bench']), false)
})
