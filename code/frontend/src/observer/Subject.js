// Observer-pattern subject. subscribe/unsubscribe are arrow fields so they stay
// bound when passed around (useSyncExternalStore needs that).
export default class Subject {
  #observers = new Set()

  subscribe = (observer) => {
    this.#observers.add(observer)
    return () => this.unsubscribe(observer)
  }

  unsubscribe = (observer) => {
    this.#observers.delete(observer)
  }

  notify(...args) {
    // Copy, so an observer can unsubscribe while being notified
    for (const observer of [...this.#observers]) {
      observer(...args)
    }
  }
}
