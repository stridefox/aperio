import client from './client'

// Backend responses follow ResponseModel: the payload is in api_data.data
export const unwrap = (response) => response.data.api_data.data

export const encodeId = (id) => encodeURIComponent(String(id))

// Standard REST calls for one collection, e.g. crudFor('/users')
export function crudFor(basePath) {
  return {
    list: (params) => client.get(basePath, { params }).then(unwrap),
    get: (id) => client.get(`${basePath}/${encodeId(id)}`).then(unwrap),
    create: (body) => client.post(basePath, body).then(unwrap),
    update: (id, body) => client.patch(`${basePath}/${encodeId(id)}`, body).then(unwrap),
    remove: (id) => client.delete(`${basePath}/${encodeId(id)}`).then(unwrap),
  }
}
