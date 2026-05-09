<script>
  import { user } from '$lib/stores.js';
  import { goto } from '$app/navigation';
  import { onMount } from 'svelte';
  import Sidebar from '$lib/components/Sidebar.svelte';

  onMount(() => {
    if (!$user) {
      goto('/login');
    }
  });
</script>

{#if $user}
  <div class="flex h-screen overflow-hidden bg-slate-950">
    <!-- Sidebar — hidden on small screens -->
    <div class="hidden md:flex flex-shrink-0">
      <Sidebar />
    </div>

    <!-- Main content -->
    <main class="flex-1 overflow-y-auto" id="main-content">
      <slot />
    </main>
  </div>
{/if}
