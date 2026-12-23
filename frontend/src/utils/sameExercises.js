/**
 * Whether two lists have the same exercises in the same order
 * @param {string[]} a - Exercise IDs
 * @param {string[]} b - Exercise IDs
 * @returns {boolean} True when nothing differs
 */
export const sameExercises = (a, b) => a.length === b.length && a.every((id, i) => id === b[i])
