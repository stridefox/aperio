import client from './client'
import { crudFor, encodeId, unwrap } from './resource'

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

export const deliverables = {
  listFor: (researchId) =>
    client.get('/research/deliverables/view/all', { params: { research_id: researchId } }).then((r) => unwrap(r).output),
  create: (body) => client.post('/research/deliverables/add', body).then(unwrap),
  update: (deliverableId, changes) => updateFields('/research/deliverables/update', 'deliverable_id', deliverableId, changes),
  remove: (deliverableId) => client.delete(`/research/deliverables/remove/${encodeId(deliverableId)}`).then(unwrap),
  listAssignees: (deliverableId) =>
    client.get(`/research/deliverables/assignees/${encodeId(deliverableId)}`).then((r) => unwrap(r).output),
  assign: (deliverableId, userId) =>
    client.post('/research/deliverables/assignees/add', { deliverable_id: deliverableId, user_id: userId }).then(unwrap),
  unassign: (deliverableId, userId) =>
    client.delete(`/research/deliverables/assignees/remove/${encodeId(deliverableId)}/${encodeId(userId)}`).then(unwrap),
}

// Stubs: the backend has no literature or experiment routes yet, so these paths are proposals
// Keyed by doi, which contains slashes, so crudFor URL-encodes it
export const literatures = {
  ...crudFor('/research/literatures'),
  listAuthors: (doi) => client.get(`/research/literatures/${encodeId(doi)}/authors`).then(unwrap),
}

export const experiments = {
  ...crudFor('/research/experiments'),
  listResults: (experimentId) =>
    client.get(`/research/experiments/${encodeId(experimentId)}/results`).then(unwrap),
  addResult: (experimentId, body) =>
    client.post(`/research/experiments/${encodeId(experimentId)}/results`, body).then(unwrap),
  updateResult: (experimentId, resultId, body) =>
    client
      .patch(`/research/experiments/${encodeId(experimentId)}/results/${encodeId(resultId)}`, body)
      .then(unwrap),
  removeResult: (experimentId, resultId) =>
    client
      .delete(`/research/experiments/${encodeId(experimentId)}/results/${encodeId(resultId)}`)
      .then(unwrap),
}
