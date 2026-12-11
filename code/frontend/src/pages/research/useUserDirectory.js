import { useCallback } from 'react'
import { users } from '../../api/admin'
import { useAuth } from '../../auth/useAuth'
import { useAllItems } from '../admin/useAllItems'

async function fetchAllUsers() {
  const items = []
  for (let skip = 0; ; skip += 100) {
    const page = await users.list({ skip, limit: 100 })
    items.push(...page.items)
    if (!page.hasMore) return items
  }
}

const noUsers = () => Promise.resolve([])

export const userLabel = (user) => `${user.first_name} ${user.last_name} (${user.username})`

// Everyone's names, when the current user may list users; otherwise people are shown and picked by ID
export function useUserDirectory() {
  const { user } = useAuth()
  const canList = Boolean(user?.permissions?.includes('view_all_users'))
  const list = useAllItems(canList ? fetchAllUsers : noUsers, 0, 'Could not load users')
  const nameOf = useCallback(
    (userId) => {
      const match = list.items.find((item) => item.user_id === userId)
      return match ? userLabel(match) : `User #${userId}`
    },
    [list.items],
  )
  return { canList, users: list.items, nameOf }
}
