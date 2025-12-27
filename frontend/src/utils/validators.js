/**
 * Validate email format
 * @param {string} email - Email to validate
 * @returns {boolean} True if valid email format
 */
export const isValidEmail = (email) => {
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  return emailRegex.test(email)
}

/**
 * Validate password strength
 * @param {string} password - Password to validate
 * @returns {object} Validation result with isValid and message
 */
export const validatePassword = (password) => {
  if (!password) {
    return { isValid: false, message: 'You forgot your password! Can\'t enter the gym without your key!' }
  }
  if (password.length < 6) {
    return { isValid: false, message: 'Password too weak! Bulk it up with at least 6 characters!' }
  }
  return { isValid: true, message: '' }
}

/**
 * Validate exercise name
 * @param {string} name - Exercise name to validate
 * @returns {object} Validation result with isValid and message
 */
export const validateExerciseName = (name) => {
  if (!name || name.trim().length === 0) {
    return { isValid: false, message: 'Every exercise needs a name! What are we calling this movement?' }
  }
  if (name.trim().length > 255) {
    return { isValid: false, message: 'Exercise name too long! Keep it short and punchy!' }
  }
  return { isValid: true, message: '' }
}

/**
 * Validate weight value
 * @param {number} weight - Weight to validate
 * @returns {object} Validation result with isValid and message
 */
export const validateWeight = (weight) => {
  if (weight === null || weight === undefined || weight === '') {
    return { isValid: false, message: 'Missing weight! How much are you lifting, champ?' }
  }
  const numWeight = Number(weight)
  if (isNaN(numWeight) || numWeight < 0) {
    return { isValid: false, message: 'Weight can\'t be negative! We\'re lifting up, not down!' }
  }
  if (numWeight > 9999) {
    return { isValid: false, message: 'That\'s way too heavy! Even the strongest lifters have limits!' }
  }
  return { isValid: true, message: '' }
}

/**
 * Validate reps value
 * @param {number} reps - Reps to validate
 * @returns {object} Validation result with isValid and message
 */
export const validateReps = (reps) => {
  if (reps === null || reps === undefined || reps === '') {
    return { isValid: false, message: 'Rep count missing! How many did you crush?' }
  }
  const numReps = Number(reps)
  if (isNaN(numReps) || numReps < 1 || !Number.isInteger(numReps)) {
    return { isValid: false, message: 'Rep count must be a whole number! No half-reps allowed!' }
  }
  if (numReps > 999) {
    return { isValid: false, message: 'That\'s too many reps! Even marathon runners take breaks!' }
  }
  return { isValid: true, message: '' }
}
