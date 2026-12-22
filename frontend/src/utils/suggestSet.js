/**
 * Values to offer for the next set: today's weight, and the reps of the same set last time
 * @param {Array} todaySets - Sets already logged today, in order
 * @param {Array} lastSets - Sets from the previous workout, in order
 * @returns {{weight: string, reps: string}} Input values, empty when there is nothing to go by
 */
export const suggestSet = (todaySets, lastSets) => {
  const previous = todaySets[todaySets.length - 1]
  const sameSet = lastSets[todaySets.length] ?? lastSets[lastSets.length - 1]

  return {
    weight: String(previous?.weight ?? sameSet?.weight ?? ''),
    reps: String(sameSet?.reps ?? previous?.reps ?? ''),
  }
}
