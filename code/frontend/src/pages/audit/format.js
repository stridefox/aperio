export function formatTimestamp(value) {
  return value ? new Date(value).toLocaleString() : '—'
}

export function formatUser(entry) {
  return entry.created_by_username ?? `User ${entry.created_by}`
}

// old_data / updated_data are JSON strings written by the audit triggers
export function formatChangeData(value) {
  if (value == null) return '—'
  try {
    return JSON.stringify(JSON.parse(value), null, 2)
  } catch {
    return value
  }
}
