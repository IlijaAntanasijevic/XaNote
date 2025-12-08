import { useState, useEffect, useRef } from 'react'
import './ExerciseSearch.css'

const ExerciseSearch = ({ onSearch }) => {
  const [searchTerm, setSearchTerm] = useState('')
  const debounceTimerRef = useRef(null)

  useEffect(() => {
    // Clear existing timer
    if (debounceTimerRef.current) {
      clearTimeout(debounceTimerRef.current)
    }

    // Set new timer for debounced search
    debounceTimerRef.current = setTimeout(() => {
      onSearch(searchTerm)
    }, 300) // 300ms debounce delay

    // Cleanup on unmount
    return () => {
      if (debounceTimerRef.current) {
        clearTimeout(debounceTimerRef.current)
      }
    }
  }, [searchTerm, onSearch])

  const handleClear = () => {
    setSearchTerm('')
  }

  return (
    <div className="exercise-search">
      <div className="search-input-wrapper">
        <input
          type="text"
          className="search-input"
          placeholder="Search exercises..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          aria-label="Search exercises"
        />
        {searchTerm && (
          <button
            type="button"
            className="clear-search-btn"
            onClick={handleClear}
            aria-label="Clear search"
          >
            ✕
          </button>
        )}
      </div>
    </div>
  )
}

export default ExerciseSearch
