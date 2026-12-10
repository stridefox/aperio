import { useEffect, useState } from 'react'
import { getErrorMessage } from '../../api/client'

// Loads a whole list; bump reloadKey to fetch it again
export function useAllItems(fetchAll, reloadKey = 0, errorText = 'Could not load this list') {
  const [result, setResult] = useState({ key: null, error: '', items: [] })

  useEffect(() => {
    let ignore = false
    fetchAll()
      .then((items) => {
        if (!ignore) setResult({ key: reloadKey, error: '', items })
      })
      .catch((error) => {
        if (!ignore) setResult({ key: reloadKey, error: getErrorMessage(error, errorText), items: [] })
      })
    return () => {
      ignore = true
    }
  }, [fetchAll, reloadKey, errorText])

  const loading = result.key !== reloadKey
  return { loading, error: loading ? '' : result.error, items: result.items }
}
