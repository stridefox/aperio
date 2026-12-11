// The professions the backend accepts for an author (validate_profession in the literatures SQL)
export const PROFESSIONS = [
  'professor',
  'researcher',
  'scientist',
  'engineer',
  'student',
  'author',
  'editor',
  'medical practitioner',
  'analyst',
  'mental health professional',
  'professor of practice',
  'technical writer',
  'archeologist',
  'archivist',
  'curator',
]

export const authorName = (author) => [author.first_name, author.last_name].filter(Boolean).join(' ')

export const isUrl = (value) => /^https?:\/\//i.test(value ?? '')
