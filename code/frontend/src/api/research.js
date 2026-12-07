// Stubs: the backend's research routers have no routes yet, so these paths are proposals
import client from './client'
import { crudFor, encodeId, unwrap } from './resource'

export const research = crudFor('/research')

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

export const deliverables = {
  ...crudFor('/research/deliverables'),
  assign: (deliverableId, userId) =>
    client.post(`/research/deliverables/${encodeId(deliverableId)}/assignments`, { user_id: userId }).then(unwrap),
  unassign: (deliverableId, userId) =>
    client
      .delete(`/research/deliverables/${encodeId(deliverableId)}/assignments/${encodeId(userId)}`)
      .then(unwrap),
}
