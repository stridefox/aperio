import { useSyncExternalStore } from 'react'

// The subject's getSnapshot must return the same object until the state changes,
// or React re-renders forever.
export function useSubject(subject) {
  return useSyncExternalStore(subject.subscribe, subject.getSnapshot)
}
