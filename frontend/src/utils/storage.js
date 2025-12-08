/**
 * Local storage utility functions for managing app data
 */

const STORAGE_KEYS = {
  ACCESS_TOKEN: 'access_token',
  ACTIVE_SESSION: 'active_session',
  USER_PREFERENCES: 'user_preferences',
}

/**
 * Get item from local storage
 * @param {string} key - Storage key
 * @returns {any} Parsed value or null
 */
export const getStorageItem = (key) => {
  try {
    const item = localStorage.getItem(key)
    return item ? JSON.parse(item) : null
  } catch (error) {
    console.error(`Error reading from localStorage: ${key}`, error)
    return null
  }
}

/**
 * Set item in local storage
 * @param {string} key - Storage key
 * @param {any} value - Value to store
 */
export const setStorageItem = (key, value) => {
  try {
    localStorage.setItem(key, JSON.stringify(value))
  } catch (error) {
    console.error(`Error writing to localStorage: ${key}`, error)
  }
}

/**
 * Remove item from local storage
 * @param {string} key - Storage key
 */
export const removeStorageItem = (key) => {
  try {
    localStorage.removeItem(key)
  } catch (error) {
    console.error(`Error removing from localStorage: ${key}`, error)
  }
}

/**
 * Clear all storage
 */
export const clearStorage = () => {
  try {
    localStorage.clear()
  } catch (error) {
    console.error('Error clearing localStorage', error)
  }
}

/**
 * Get access token
 * @returns {string|null} Access token
 */
export const getAccessToken = () => {
  return localStorage.getItem(STORAGE_KEYS.ACCESS_TOKEN)
}

/**
 * Set access token
 * @param {string} token - Access token
 */
export const setAccessToken = (token) => {
  localStorage.setItem(STORAGE_KEYS.ACCESS_TOKEN, token)
}

/**
 * Remove access token
 */
export const removeAccessToken = () => {
  localStorage.removeItem(STORAGE_KEYS.ACCESS_TOKEN)
}

/**
 * Get active session data
 * @returns {object|null} Active session data
 */
export const getActiveSession = () => {
  return getStorageItem(STORAGE_KEYS.ACTIVE_SESSION)
}

/**
 * Set active session data
 * @param {object} session - Session data
 */
export const setActiveSession = (session) => {
  setStorageItem(STORAGE_KEYS.ACTIVE_SESSION, session)
}

/**
 * Remove active session data
 */
export const removeActiveSession = () => {
  removeStorageItem(STORAGE_KEYS.ACTIVE_SESSION)
}

export { STORAGE_KEYS }
