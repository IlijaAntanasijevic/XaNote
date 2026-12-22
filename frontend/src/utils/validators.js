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
    return { isValid: false, message: 'Enter your password' }
  }
  if (password.length < 6) {
    return { isValid: false, message: 'Use at least 6 characters for the password' }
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
    return { isValid: false, message: 'Enter a name' }
  }
  if (name.trim().length > 255) {
    return { isValid: false, message: 'Use at most 255 characters' }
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
    return { isValid: false, message: 'Enter the weight' }
  }
  const numWeight = Number(weight)
  if (isNaN(numWeight) || numWeight < 0) {
    return { isValid: false, message: 'Weight can\'t be negative' }
  }
  if (numWeight > 9999) {
    return { isValid: false, message: 'Enter a weight under 10,000 kg' }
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
    return { isValid: false, message: 'Enter the reps' }
  }
  const numReps = Number(reps)
  if (isNaN(numReps) || numReps < 1 || !Number.isInteger(numReps)) {
    return { isValid: false, message: 'Reps must be a whole number' }
  }
  if (numReps > 999) {
    return { isValid: false, message: 'Enter fewer than 1,000 reps' }
  }
  return { isValid: true, message: '' }
}
