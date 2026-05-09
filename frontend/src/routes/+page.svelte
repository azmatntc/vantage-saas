<script>
  import { goto } from '$app/navigation';
  import { onMount } from 'svelte';
  import { user } from '$lib/stores.js';

  onMount(() => {
    if ($user) {
      goto('/app/dashboard');
    } else {
      goto('/login');
    }
  });
</script>
