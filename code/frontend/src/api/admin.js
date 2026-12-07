// Stubs: the backend's users, roles and permissions routers have no routes yet, so these paths are proposals
import client from './client'
import { crudFor, encodeId, unwrap } from './resource'

export const users = crudFor('/users')

export const roles = {
  ...crudFor('/roles'),
  listPermissions: (roleId) => client.get(`/roles/${encodeId(roleId)}/permissions`).then(unwrap),
  grantPermission: (roleId, permissionId) =>
    client.post(`/roles/${encodeId(roleId)}/permissions`, { permission_id: permissionId }).then(unwrap),
  revokePermission: (roleId, permissionId) =>
    client.delete(`/roles/${encodeId(roleId)}/permissions/${encodeId(permissionId)}`).then(unwrap),
}

export const permissions = crudFor('/permissions')
