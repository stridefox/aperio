export function emptyFilters(fields) {
  return Object.fromEntries(fields.map((field) => [field.name, '']))
}

// Empty filter fields are left out so the backend doesn't reject them
export function withoutEmpty(params) {
  return Object.fromEntries(Object.entries(params).filter(([, value]) => value !== '' && value != null))
}
