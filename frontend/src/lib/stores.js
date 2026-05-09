import { writable } from 'svelte/store';

export const user = writable(null);
export const org = writable(null);
export const dashboards = writable([]);
export const dataSources = writable([]);
export const notifications = writable([]);

/** Add a toast notification. Removes itself after 4 seconds. */
export function notify(message, type = 'info') {
  const id = Date.now();
  notifications.update((n) => [...n, { id, message, type }]);
  setTimeout(() => {
    notifications.update((n) => n.filter((x) => x.id !== id));
  }, 4000);
}
