import { formatDate } from '../../utils/formatters'

const WIDTH = 320
const TOP = 20
const BOTTOM = 116
const RIGHT = WIDTH - 40 // Leaves room for the kg labels

/**
 * Top weight per workout, oldest first. The list under it holds the exact values.
 */
const WeightChart = ({ points }) => {
  const weights = points.map(p => p.weight)
  const min = Math.min(...weights)
  const max = Math.max(...weights)

  const x = (index) => 6 + (index / (points.length - 1)) * (RIGHT - 12)
  const y = (weight) => max === min ? (TOP + BOTTOM) / 2 : BOTTOM - ((weight - min) / (max - min)) * (BOTTOM - TOP)

  const last = points.length - 1

  return (
    <svg
      className="weight-chart"
      viewBox={`0 0 ${WIDTH} 144`}
      role="img"
      aria-label={`Top weight per workout, from ${weights[0]} to ${weights[last]} kg`}
    >
      {[...new Set([min, max])].map(weight => (
        <g key={weight}>
          <line className="grid" x1="0" x2={RIGHT} y1={y(weight)} y2={y(weight)} />
          <text x={WIDTH} y={y(weight) + 4} textAnchor="end">{weight}</text>
        </g>
      ))}
      <polyline className="line" points={points.map((p, i) => `${x(i)},${y(p.weight)}`).join(' ')} />
      <circle className="latest" cx={x(last)} cy={y(weights[last])} r="5" />
      {points.map((p, i) => (
        <circle key={i} cx={x(i)} cy={y(p.weight)} r="10" fill="transparent">
          <title>{`${formatDate(p.date)}: ${p.weight} kg`}</title>
        </circle>
      ))}
      <text x="0" y="140">{formatDate(points[0].date)}</text>
      <text x={RIGHT} y="140" textAnchor="end">{formatDate(points[last].date)}</text>
    </svg>
  )
}

export default WeightChart
