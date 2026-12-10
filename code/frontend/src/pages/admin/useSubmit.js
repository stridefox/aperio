import { useState } from 'react'
import { getErrorMessage } from '../../api/client'

// Runs an action from a dialog, keeping the dialog open with the error if it fails
export function useSubmit(action, onDone) {
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')

  async function submit(event) {
    event?.preventDefault()
    setSubmitting(true)
    setError('')
    try {
      onDone(await action())
    } catch (err) {
      setError(getErrorMessage(err))
      setSubmitting(false)
    }
  }

  return { submitting, error, submit }
}
