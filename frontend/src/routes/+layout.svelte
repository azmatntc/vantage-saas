<script>
  import '../app.css';
  import { notifications } from '$lib/stores.js';
</script>

<div class="skeleton-theme-skeleton">
  <slot />

  <!-- Toast Notifications -->
  <div class="fixed top-4 right-4 z-50 flex flex-col gap-2 max-w-sm" aria-live="polite" aria-label="Notifications">
    {#each $notifications as n (n.id)}
      <div
        class="px-4 py-3 rounded-lg shadow-lg text-sm font-medium flex items-center gap-2 transition-all"
        class:bg-green-600={n.type === 'success'}
        class:bg-red-600={n.type === 'error'}
        class:bg-indigo-600={n.type === 'info'}
        class:text-white={true}
        role="alert"
      >
        <span>{n.type === 'success' ? '✅' : n.type === 'error' ? '❌' : 'ℹ️'}</span>
        {n.message}
      </div>
    {/each}
  </div>
</div>
