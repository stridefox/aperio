/**
 * The roles the frontend knows about.
 *
 * The login token only carries a numeric role_id, so ROLE_BY_ID maps those IDs to roles.
 * These IDs must match the rows in the backend's Roles table. They are placeholders
 * until the backend seeds its roles (or puts the role's name in the token).
 */
export const Role = {
  ADMIN: 'admin',
  AUDITOR: 'auditor',
  USER: 'user',
}

const ROLE_BY_ID = {
  1: Role.ADMIN,
  2: Role.AUDITOR,
  3: Role.USER,
}

export const ROLE_LABELS = {
  [Role.ADMIN]: 'Admin',
  [Role.AUDITOR]: 'Auditor',
  [Role.USER]: 'User',
}

/** Returns the role for a role_id, or null if the ID isn't one the frontend knows. */
export function roleFromId(roleId) {
  return ROLE_BY_ID[roleId] ?? null
}
