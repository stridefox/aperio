import client from './client'
import { encodeId, unwrap } from './resource'

// The backend updates one column per request, so an edit sends one PUT per changed field
async function updateFields(path, idField, id, changes) {
  let latest = null
  for (const [column, value] of Object.entries(changes)) {
    latest = await client.put(path, { [idField]: id, column_name: column, new_value: value }).then(unwrap)
  }
  return latest
}

export const projects = {
  listAll: () => client.get('/research/view/all').then(unwrap),
  get: (researchId) => client.get(`/research/view/${encodeId(researchId)}`).then(unwrap),
  create: (body) => client.post('/research/add', body).then(unwrap),
  update: (researchId, changes) => updateFields('/research/update', 'research_id', researchId, changes),
  remove: (researchId) => client.delete(`/research/remove/${encodeId(researchId)}`).then(unwrap),
  listMembers: (researchId) => client.get(`/research/members/${encodeId(researchId)}`).then((r) => unwrap(r).output),
  addMember: (researchId, userId) => client.post('/research/members/add', { research_id: researchId, user_id: userId }).then(unwrap),
  removeMember: (researchId, userId) =>
    client.delete(`/research/members/remove/${encodeId(researchId)}/${encodeId(userId)}`).then(unwrap),
}

// Deliverable lists are paged by limit/offset; api_url is set while more pages remain
async function fetchAllPages(path) {
  const items = []
  for (let offset = 0; ; offset += 100) {
    const response = await client.get(path, { params: { limit: 100, offset } })
    items.push(...unwrap(response))
    if (!response.data.api_url) return items
  }
}

// Deliverables live under /research.deliverables; an update replaces every field
export const deliverables = {
  listFor: (researchId) => fetchAllPages(`/research.deliverables/view/research/${encodeId(researchId)}`),
  create: (body) => client.post('/research.deliverables/add', body).then(unwrap),
  update: (deliverableId, body) => client.put(`/research.deliverables/update/${encodeId(deliverableId)}`, body).then(unwrap),
  remove: (deliverableId) => client.delete(`/research.deliverables/delete/${encodeId(deliverableId)}`).then(unwrap),
  listAssignees: (deliverableId) => fetchAllPages(`/research.deliverables/view/${encodeId(deliverableId)}/assignees`),
  assign: (deliverableId, userId) =>
    client.post('/research.deliverables/assign', { deliverable_id: deliverableId, user_id: userId }).then(unwrap),
  unassign: (deliverableId, userId) =>
    client.delete('/research.deliverables/unassign', { data: { deliverable_id: deliverableId, user_id: userId } }).then(unwrap),
}

// A DOI contains slashes, so the literature routes take it as the doi query parameter
export const literatures = {
  listForProject: (researchId) => fetchAllPages(`/research/literature/view/project/${encodeId(researchId)}`),
  listForDeliverable: (deliverableId) => fetchAllPages(`/research/literature/view/deliverable/${encodeId(deliverableId)}`),
  get: (doi) => client.get('/research/literature/view', { params: { doi } }).then(unwrap),
  // authors are attributed by name and profession; an author already on file is reused
  create: (literature, authors) => client.post('/research/literature/add', { inputinfo: literature, authors }).then(unwrap),
  update: (doi, literature, authors) =>
    client.put('/research/literature/update', { inputinfo: literature, authors }, { params: { doi } }).then(unwrap),
  remove: (doi) => client.delete('/research/literature/remove', { params: { doi } }).then(unwrap),
  unattribute: (doi, authorId) => client.delete('/research/attribution/remove', { params: { doi, author: authorId } }).then(unwrap),
}

export const authors = {
  update: (authorId, body) => client.put('/research/authors/update', body, { params: { author_id: authorId } }).then(unwrap),
}

// Experiments live under /research.experiments; results are addressed by result_id
const E = '/research.experiments'

export const experiments = {
  listForProject: (researchId) => fetchAllPages(`${E}/view/research/${encodeId(researchId)}`),
  listForDeliverable: (deliverableId) => fetchAllPages(`${E}/view/deliverable/${encodeId(deliverableId)}`),
  create: (body) => client.post(`${E}/add`, body).then(unwrap),
  update: (experimentId, body) => client.put(`${E}/update/${encodeId(experimentId)}`, body).then(unwrap),
  remove: (experimentId) => client.delete(`${E}/delete/${encodeId(experimentId)}`).then(unwrap),
  listResults: (experimentId) => fetchAllPages(`${E}/results/view/${encodeId(experimentId)}`),
  addResult: (experimentId, body) => client.post(`${E}/results/add/${encodeId(experimentId)}`, body).then(unwrap),
  updateResult: (resultId, body) => client.put(`${E}/results/update/${encodeId(resultId)}`, body).then(unwrap),
  removeResult: (resultId) => client.delete(`${E}/results/delete/${encodeId(resultId)}`).then(unwrap),
}
