// The backend sends and accepts naive datetimes ("2027-06-01T00:00:00"); the forms only pick dates
export const toDateInput = (value) => (value ? value.slice(0, 10) : '')

export const fromDateInput = (value) => (value ? `${value}T00:00:00` : null)

export const formatDate = (value) => (value ? new Date(value).toLocaleDateString() : '—')

// Only the fields whose value differs from the original, for one-column-at-a-time updates
export function changedFields(original, form) {
  return Object.fromEntries(Object.entries(form).filter(([key, value]) => (original[key] ?? null) !== (value ?? null)))
}
