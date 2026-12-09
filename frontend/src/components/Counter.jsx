export default function Counter({
  id,
  label,
  min = 0,
  max,
  value,
  onChange,
  hint,
}) {
  const atual = Number(value) || 0
  const minimo = Number(min)
  const maximo = max == null ? Infinity : Number(max)

  return (
    <div className="counter">
      <label htmlFor={id} className="form-label">
        {label}
      </label>
      <div className="input-group">
        <button
          type="button"
          className="btn btn-outline-secondary"
          aria-label={`Diminuir ${label}`}
          disabled={atual <= minimo}
          onClick={() => onChange(Math.max(minimo, atual - 1))}
        >
          −
        </button>
        <input
          id={id}
          className="form-control text-center"
          type="number"
          min={minimo}
          max={Number.isFinite(maximo) ? maximo : undefined}
          value={atual}
          readOnly
        />
        <button
          type="button"
          className="btn btn-outline-secondary"
          aria-label={`Aumentar ${label}`}
          disabled={atual >= maximo}
          onClick={() => onChange(Math.min(maximo, atual + 1))}
        >
          +
        </button>
      </div>
      {hint && <small className="text-secondary">{hint}</small>}
    </div>
  )
}
