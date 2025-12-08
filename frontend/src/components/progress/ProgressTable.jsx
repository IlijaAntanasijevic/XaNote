import { useState, useMemo } from 'react'
import { formatDate, formatWeight } from '../../utils/formatters'
import './ProgressTable.css'

/**
 * ProgressTable Component
 * 
 * Displays workout data in a tabular format with sorting capability.
 * Shows date, sets, weights, and reps for each workout session.
 * Supports sorting by date (default: chronological order).
 * 
 * Requirements: 6.4
 */
const ProgressTable = ({ progressionData }) => {
  const [sortOrder, setSortOrder] = useState('asc') // 'asc' for chronological, 'desc' for reverse

  // Sort progression data based on current sort order
  const sortedData = useMemo(() => {
    if (!progressionData || progressionData.length === 0) {
      return []
    }

    const sorted = [...progressionData].sort((a, b) => {
      const dateA = new Date(a.session_date)
      const dateB = new Date(b.session_date)
      
      if (sortOrder === 'asc') {
        return dateA - dateB // Oldest first (chronological)
      } else {
        return dateB - dateA // Newest first (reverse chronological)
      }
    })

    return sorted
  }, [progressionData, sortOrder])

  const toggleSortOrder = () => {
    setSortOrder(prev => prev === 'asc' ? 'desc' : 'asc')
  }

  if (!progressionData || progressionData.length === 0) {
    return (
      <div className="empty-table">
        <p>No progression data available</p>
      </div>
    )
  }

  return (
    <div className="progress-table-container">
      <table className="progress-table">
        <thead>
          <tr>
            <th className="sortable" onClick={toggleSortOrder}>
              Date
              <span className="sort-indicator">
                {sortOrder === 'asc' ? '↑' : '↓'}
              </span>
            </th>
            <th>Sets</th>
            <th>Volume</th>
          </tr>
        </thead>
        <tbody>
          {sortedData.map((session, index) => {
            // Calculate total volume (sum of weight × reps for all sets)
            const totalVolume = session.sets.reduce(
              (sum, set) => sum + (parseFloat(set.weight) * parseInt(set.reps)),
              0
            )

            // Find max weight in this session
            const maxWeight = Math.max(...session.sets.map(s => parseFloat(s.weight)))

            return (
              <tr key={session.session_id || index}>
                <td className="date-cell">
                  {formatDate(session.session_date)}
                </td>
                <td className="sets-cell">
                  {session.sets.map((set, setIndex) => {
                    const isMaxWeight = parseFloat(set.weight) === maxWeight
                    return (
                      <span key={setIndex} className="set-item">
                        <span className={isMaxWeight ? 'weight-highlight' : ''}>
                          {formatWeight(set.weight)}
                        </span>
                        {' × '}
                        {set.reps}
                      </span>
                    )
                  })}
                </td>
                <td>
                  {totalVolume.toLocaleString()} kg
                </td>
              </tr>
            )
          })}
        </tbody>
      </table>
    </div>
  )
}

export default ProgressTable
