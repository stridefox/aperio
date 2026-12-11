import client from './client'
import { encodeId, unwrap } from './resource'

// QueryLog and DataChangeLog are append-only, so they are read-only here
export const queryLog = {
  list: (params) => client.get('/audit/query-logs/view/all', { params }).then(unwrap),
  get: (queryId) => client.get(`/audit/query-logs/view/${encodeId(queryId)}`).then(unwrap),
}

export const dataChanges = {
  list: (params) => client.get('/audit/data-changes/view/all', { params }).then(unwrap),
}

export const piiPolicies = {
  list: (params) => client.get('/audit/pii-policies/view/all', { params }).then(unwrap),
  get: (policyId) => client.get(`/audit/pii-policies/view/${encodeId(policyId)}`).then(unwrap),
  create: (body) => client.post('/audit/pii-policies/add', body).then(unwrap),
  update: (policyId, body) => client.put(`/audit/pii-policies/update/${encodeId(policyId)}`, body).then(unwrap),
  remove: (policyId) => client.delete(`/audit/pii-policies/delete/${encodeId(policyId)}`).then(unwrap),
}
