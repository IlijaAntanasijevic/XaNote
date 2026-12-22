import { useId } from 'react'

const NumberStepper = ({ label, step, value, onChange, disabled }) => {
  const id = useId()

  const change = (amount) => {
    const result = Math.max(0, (parseFloat(value) || 0) + amount)
    onChange(parseFloat(result.toFixed(2)).toString())
  }

  return (
    <div className="stepper">
      <label htmlFor={id}>{label}</label>
      <button type="button" onClick={() => change(-step)} disabled={disabled} aria-label={`${step} ${label} less`}>
        −
      </button>
      <input
        id={id}
        className={value.length > 4 ? 'long' : undefined}
        type="number"
        inputMode={step % 1 ? 'decimal' : 'numeric'}
        step="any"
        min="0"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        onFocus={(e) => e.target.select()}
        placeholder="0"
        disabled={disabled}
      />
      <button type="button" onClick={() => change(step)} disabled={disabled} aria-label={`${step} ${label} more`}>
        +
      </button>
    </div>
  )
}

export default NumberStepper
