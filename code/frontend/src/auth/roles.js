// The token only carries role_id. These IDs must match the backend's Roles table;
// they're placeholders until the backend seeds its roles.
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

export function roleFromId(roleId) {
  return ROLE_BY_ID[roleId] ?? null
}
