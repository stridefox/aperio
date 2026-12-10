import client from './client'
import { crudFor, encodeId, unwrap } from './resource'

// The list returns no total; api_url holds the next page's URL when there is one
export const users = {
  list: ({ skip = 0, limit = 15 } = {}) =>
    client
      .get('/users/view/all', { params: { skip, limit } })
      .then((response) => ({ items: unwrap(response), hasMore: Boolean(response.data.api_url) })),
  get: (userId) => client.get(`/users/view/${encodeId(userId)}`).then(unwrap),
  create: (body) => client.post('/users/add', body).then(unwrap),
  updatePassword: (userId, newPassword) =>
    client.put('/users/update/password', { user_id: userId, new_password: newPassword }).then(unwrap),
  suspend: (userId) => client.put('/users/suspend', null, { params: { user_id: userId } }).then(unwrap),
  remove: (userId) => client.delete('/users/remove', { params: { user_id: userId } }).then(unwrap),
}

// Stubs: the backend's roles and permissions routers have no routes yet, so these paths are proposals

export const roles = {
  ...crudFor('/roles'),
  listPermissions: (roleId) => client.get(`/roles/${encodeId(roleId)}/permissions`).then(unwrap),
  grantPermission: (roleId, permissionId) =>
    client.post(`/roles/${encodeId(roleId)}/permissions`, { permission_id: permissionId }).then(unwrap),
  revokePermission: (roleId, permissionId) =>
    client.delete(`/roles/${encodeId(roleId)}/permissions/${encodeId(permissionId)}`).then(unwrap),
}

export const permissions = crudFor('/permissions')
