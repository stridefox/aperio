import { useEffect, useState } from 'react'
import { getErrorMessage } from '../../api/client'
import { withoutEmpty } from './filters'

export function usePagedList(fetchPage, filters) {
  const [page, setPage] = useState(0)
  const [rowsPerPage, setRowsPerPage] = useState(25)
  const [result, setResult] = useState({ key: null, error: '', data: null })

  const params = withoutEmpty({ ...filters, limit: rowsPerPage, offset: page * rowsPerPage })
  const key = JSON.stringify(params)

  useEffect(() => {
    let ignore = false
    fetchPage(JSON.parse(key))
      .then((data) => {
        if (!ignore) setResult({ key, error: '', data })
      })
      .catch((error) => {
        if (!ignore) setResult({ key, error: getErrorMessage(error, 'Could not load entries'), data: null })
      })
    return () => {
      ignore = true
    }
  }, [fetchPage, key])

  // The previous page stays on screen until the new one arrives
  const loading = result.key !== key

  return {
    loading,
    error: loading ? '' : result.error,
    items: result.data?.items ?? [],
    total: result.data?.total ?? 0,
    page,
    rowsPerPage,
    setPage,
    setRowsPerPage: (value) => {
      setRowsPerPage(value)
      setPage(0)
    },
  }
}
