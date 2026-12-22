import { formatDate, formatSets } from '../../utils/formatters'
import WeightChart from './WeightChart'

const topWeight = (session) => Math.max(...session.sets.map(s => Number(s.weight)))

const volume = (session) => session.sets.reduce((sum, s) => sum + Number(s.weight) * Number(s.reps), 0)

const describeChange = (difference, date) => {
  if (difference === 0) return `Same as on ${formatDate(date)}`
  const amount = parseFloat(Math.abs(difference).toFixed(2))
  return `${amount} kg ${difference > 0 ? 'more' : 'less'} than on ${formatDate(date)}`
}

/**
 * Progress of one exercise: current top weight, its trend, and every workout newest first
 */
const ProgressList = ({ progressionData }) => {
  const sessions = [...progressionData].sort((a, b) => new Date(a.session_date) - new Date(b.session_date))
  const points = sessions.map(s => ({ date: s.session_date, weight: topWeight(s) }))
  const first = points[0]
  const latest = points[points.length - 1]
  const usesWeight = points.some(p => p.weight > 0)

  return (
    <>
      {usesWeight && (
        <>
          <p className="top-weight">{latest.weight}<small>kg</small></p>
          {points.length > 1 && (
            <>
              <p className="muted">{describeChange(latest.weight - first.weight, first.date)}</p>
              <WeightChart points={points} />
            </>
          )}
        </>
      )}

      <ul className="list">
        {sessions.reverse().map((session) => (
          <li key={session.session_id} className="list-row">
            <span>
              {formatSets(session.sets)}
              <br />
              <span className="muted">{formatDate(session.session_date)}</span>
              {session.suggested_weight && (
                <>
                  <br />
                  Next time {Number(session.suggested_weight)} kg
                </>
              )}
            </span>
            {usesWeight && <span className="muted">{volume(session).toLocaleString('en-US')} kg total</span>}
          </li>
        ))}
      </ul>
    </>
  )
}

export default ProgressList
