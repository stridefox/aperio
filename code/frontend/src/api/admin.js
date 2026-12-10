import client from './client'
import { encodeId, unwrap } from './resource'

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

// Roles and permissions are short lists, so pages load every page at once
async function fetchAll(path) {
  const items = []
  for (let skip = 0; ; skip += 100) {
    const response = await client.get(path, { params: { skip, limit: 100 } })
    items.push(...unwrap(response))
    if (!response.data.api_url) return items
  }
}

export const roles = {
  listAll: () => fetchAll('/roles/view/all'),
  get: (roleId) => client.get(`/roles/view/${encodeId(roleId)}`).then(unwrap),
  create: (body) => client.post('/roles/add', body).then(unwrap),
  remove: (roleId) => client.delete(`/roles/delete/${encodeId(roleId)}`).then(unwrap),
}

export const permissions = {
  listAll: () => fetchAll('/permissions/view/all'),
}
