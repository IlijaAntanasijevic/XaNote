import { useState, useEffect, useRef } from 'react'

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

  return (
    <input
      type="search"
      className="field"
      placeholder="Search exercises"
      value={searchTerm}
      onChange={(e) => setSearchTerm(e.target.value)}
      aria-label="Search exercises"
    />
  )
}

export default ExerciseSearch
