<script>
  import { user, notify } from '$lib/stores.js';
  import { goto } from '$app/navigation';

  let name = $state('');
  let email = $state('');
  let password = $state('');
  let orgName = $state('');
  let loading = $state(false);
  let error = $state('');

  async function handleSignup(e) {
    e.preventDefault();
    loading = true;
    error = '';
    try {
      const res = await fetch('/api/auth/register', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name, email, password, org_name: orgName }),
        credentials: 'include',
      });
      if (!res.ok) {
        const data = await res.json();
        throw new Error(data.detail || 'Registration failed');
      }
      notify('Account created! Please sign in.', 'success');
      goto('/login');
    } catch (err) {
      error = err.message;
    } finally {
      loading = false;
    }
  }
</script>

<svelte:head>
  <title>Create Account — Vantage</title>
</svelte:head>

<div class="min-h-screen bg-slate-950 flex items-center justify-center px-4">
  <div class="w-full max-w-sm">
    <div class="text-center mb-8">
      <span class="text-4xl">⚡</span>
      <h1 class="text-2xl font-bold text-white mt-2">Vantage</h1>
      <p class="text-slate-400 text-sm mt-1">Start your 14-day free trial</p>
    </div>

    <div class="bg-slate-900 border border-slate-700 rounded-2xl p-6 shadow-xl">
      <h2 class="text-lg font-semibold text-white mb-5">Create your account</h2>

      {#if error}
        <div class="mb-4 px-3 py-2 bg-red-600/20 border border-red-500/30 rounded-lg text-red-400 text-sm" role="alert">
          {error}
        </div>
      {/if}

      <form onsubmit={handleSignup} class="space-y-4" novalidate>
        <div>
          <label for="name" class="block text-sm font-medium text-slate-300 mb-1">Full Name</label>
          <input id="name" type="text" bind:value={name} required placeholder="Malik Abbas"
            class="w-full bg-slate-800 border border-slate-600 text-white rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500" />
        </div>
        <div>
          <label for="email" class="block text-sm font-medium text-slate-300 mb-1">Work Email</label>
          <input id="email" type="email" bind:value={email} required placeholder="you@company.com"
            class="w-full bg-slate-800 border border-slate-600 text-white rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500" />
        </div>
        <div>
          <label for="org" class="block text-sm font-medium text-slate-300 mb-1">Organization Name</label>
          <input id="org" type="text" bind:value={orgName} required placeholder="Acme Inc."
            class="w-full bg-slate-800 border border-slate-600 text-white rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500" />
        </div>
        <div>
          <label for="password" class="block text-sm font-medium text-slate-300 mb-1">Password</label>
          <input id="password" type="password" bind:value={password} required placeholder="Min 8 characters"
            class="w-full bg-slate-800 border border-slate-600 text-white rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500" />
        </div>
        <button type="submit" disabled={loading}
          class="w-full bg-indigo-600 hover:bg-indigo-700 disabled:opacity-60 text-white font-semibold py-2 rounded-lg text-sm transition-colors">
          {loading ? 'Creating account…' : 'Get Started Free'}
        </button>
      </form>

      <p class="mt-4 text-center text-sm text-slate-500">
        Already have an account? <a href="/login" class="text-indigo-400 hover:underline">Sign in</a>
      </p>
    </div>
  </div>
</div>
