// Stubs: the backend's audit router has no routes yet, so these paths are proposals
import client from './client'
import { crudFor, unwrap } from './resource'

// QueryLog and DataChangeLog are append-only, so they are read-only here
export const queryLog = {
  list: (params) => client.get('/audit/queries', { params }).then(unwrap),
}

export const dataChanges = {
  list: (params) => client.get('/audit/data-changes', { params }).then(unwrap),
}

export const piiPolicies = crudFor('/audit/pii-policies')
