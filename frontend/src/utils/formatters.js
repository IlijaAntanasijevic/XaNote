/**
 * Format a date to a readable string
 * @param {string|Date} date - The date to format
 * @returns {string} Formatted date string
 */
export const formatDate = (date) => {
  if (!date) return ''
  const d = new Date(date)
  return d.toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  })
}

/**
 * Format a timestamp to include time
 * @param {string|Date} timestamp - The timestamp to format
 * @returns {string} Formatted timestamp string
 */
export const formatDateTime = (timestamp) => {
  if (!timestamp) return ''
  const d = new Date(timestamp)
  return d.toLocaleString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  })
}

/**
 * Format duration in seconds to readable string
 * @param {number} seconds - Duration in seconds
 * @returns {string} Formatted duration (e.g., "1h 23m")
 */
export const formatDuration = (seconds) => {
  if (!seconds || seconds < 0) return '0m'
  
  const hours = Math.floor(seconds / 3600)
  const minutes = Math.floor((seconds % 3600) / 60)
  
  if (hours > 0) {
    return `${hours}h ${minutes}m`
  }
  return `${minutes}m`
}

/**
 * Format sets in one line, writing a repeated weight once
 * @param {Array<{weight: number, reps: number}>} sets - Sets in order
 * @returns {string} e.g. "80 × 8, 8, 7" or "80 × 8, 82.5 × 6"
 */
export const formatSets = (sets) =>
  sets
    .map((set, i) =>
      i > 0 && Number(sets[i - 1].weight) === Number(set.weight)
        ? set.reps
        : `${Number(set.weight)} × ${set.reps}`
    )
    .join(', ')

// Older workouts keep "No sets", there was no way to skip an exercise then
const SKIP_ADDED_AT = new Date('2026-12-23')

/**
 * Text for an exercise without sets in a finished workout
 * @param {string} startedAt - When the workout started
 * @returns {string} "Skipped" or "No sets"
 */
export const noSetsLabel = (startedAt) =>
  new Date(startedAt) >= SKIP_ADDED_AT ? 'Skipped' : 'No sets'
