<script>
  import { user, notify } from '$lib/stores.js';
  import { api } from '$lib/api.js';
  import { goto } from '$app/navigation';

  let email = $state('');
  let password = $state('');
  let loading = $state(false);
  let error = $state('');

  async function handleLogin(e) {
    e.preventDefault();
    loading = true;
    error = '';
    try {
      const result = await api.login(email, password);
      if (typeof localStorage !== 'undefined') {
        localStorage.setItem('vantage_token', result.token);
        if (result.user?.org?.id) {
          localStorage.setItem('vantage_org_id', result.user.org.id);
        }
      }
      user.set(result.user);
      notify('Welcome back!', 'success');
      goto('/app/dashboard');
    } catch (err) {
      error = err.message || 'Login failed. Check your credentials.';
    } finally {
      loading = false;
    }
  }
</script>

<svelte:head>
  <title>Sign In — Vantage</title>
</svelte:head>

<div class="min-h-screen bg-slate-950 flex items-center justify-center px-4">
  <div class="w-full max-w-sm">
    <!-- Logo -->
    <div class="text-center mb-8">
      <span class="text-4xl">⚡</span>
      <h1 class="text-2xl font-bold text-white mt-2">Vantage</h1>
      <p class="text-slate-400 text-sm mt-1">Analytics for modern teams</p>
    </div>

    <!-- Card -->
    <div class="bg-slate-900 border border-slate-700 rounded-2xl p-6 shadow-xl">
      <h2 class="text-lg font-semibold text-white mb-5">Sign in to your account</h2>

      {#if error}
        <div class="mb-4 px-3 py-2 bg-red-600/20 border border-red-500/30 rounded-lg text-red-400 text-sm" role="alert">
          {error}
        </div>
      {/if}

      <form onsubmit={handleLogin} class="space-y-4" novalidate>
        <div>
          <label for="email" class="block text-sm font-medium text-slate-300 mb-1">Email</label>
          <input
            id="email"
            type="email"
            bind:value={email}
            required
            autocomplete="email"
            placeholder="you@company.com"
            class="w-full bg-slate-800 border border-slate-600 text-white rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
        </div>

        <div>
          <label for="password" class="block text-sm font-medium text-slate-300 mb-1">Password</label>
          <input
            id="password"
            type="password"
            bind:value={password}
            required
            autocomplete="current-password"
            placeholder="••••••••"
            class="w-full bg-slate-800 border border-slate-600 text-white rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
        </div>

        <button
          type="submit"
          disabled={loading}
          class="w-full bg-indigo-600 hover:bg-indigo-700 disabled:opacity-60 text-white font-semibold py-2 rounded-lg text-sm transition-colors"
        >
          {loading ? 'Signing in…' : 'Sign In'}
        </button>
      </form>

      <p class="mt-4 text-center text-sm text-slate-500">
        No account? <a href="/signup" class="text-indigo-400 hover:underline">Sign up free</a>
      </p>
    </div>
  </div>
</div>
