<script>
  import { user, org } from '$lib/stores.js';
  import { notify } from '$lib/stores.js';
</script>

<svelte:head><title>Settings — Vantage</title></svelte:head>

<div class="p-6 space-y-6 max-w-2xl">
  <div>
    <h1 class="text-xl font-bold text-white">Settings</h1>
    <p class="text-slate-400 text-sm mt-0.5">Manage your account and organization</p>
  </div>

  <!-- Profile -->
  <div class="bg-slate-900 border border-slate-700 rounded-xl p-5">
    <h2 class="text-sm font-semibold text-slate-200 mb-4">Profile</h2>
    <div class="flex items-center gap-4 mb-4">
      <div class="w-12 h-12 rounded-full bg-indigo-600 flex items-center justify-center text-white font-bold text-lg">
        {$user?.email?.[0]?.toUpperCase() ?? 'U'}
      </div>
      <div>
        <p class="text-white font-medium">{$user?.username ?? $user?.email ?? '—'}</p>
        <p class="text-slate-400 text-sm">{$user?.email ?? '—'}</p>
        <span class="text-xs bg-indigo-600/20 text-indigo-400 border border-indigo-500/30 px-2 py-0.5 rounded-full capitalize">
          {$user?.role ?? 'viewer'}
        </span>
      </div>
    </div>
  </div>

  <!-- Organization -->
  <div class="bg-slate-900 border border-slate-700 rounded-xl p-5">
    <h2 class="text-sm font-semibold text-slate-200 mb-4">Organization</h2>
    {#if $org}
      <div class="space-y-2 text-sm">
        <div class="flex justify-between"><span class="text-slate-400">Name</span><span class="text-white">{$org.name}</span></div>
        <div class="flex justify-between"><span class="text-slate-400">Slug</span><span class="text-white">{$org.slug}</span></div>
        <div class="flex justify-between"><span class="text-slate-400">Plan</span><span class="text-indigo-400 capitalize">{$org.tier}</span></div>
        <div class="flex justify-between"><span class="text-slate-400">Org ID</span><span class="text-slate-500 font-mono text-xs">{$org.id}</span></div>
      </div>
    {:else}
      <p class="text-slate-500 text-sm">Organization data unavailable.</p>
    {/if}
  </div>

  <!-- Embed SDK -->
  <div class="bg-slate-900 border border-slate-700 rounded-xl p-5">
    <h2 class="text-sm font-semibold text-slate-200 mb-3">Embed SDK</h2>
    <p class="text-slate-400 text-sm mb-3">Embed your dashboards anywhere with a single script tag.</p>
    <pre class="bg-slate-800 rounded-lg p-3 text-xs text-slate-300 overflow-x-auto"><code>{`<script src="https://app.vantage.io/sdk/embed.js"><\/script>
<script>
  VantageSDK.init({
    embedToken: 'your-embed-token',
    container: '#dashboard',
    theme: { primaryColor: '#4f46e5' }
  });
<\/script>`}</code></pre>
  </div>
</div>
