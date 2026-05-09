<script>
  import { onMount } from 'svelte';
  import { dashboards, dataSources } from '$lib/stores.js';
  import { api } from '$lib/api.js';
  import StatCard from '$lib/components/StatCard.svelte';
  import AreaChart from '$lib/components/AreaChart.svelte';
  import FunnelChart from '$lib/components/FunnelChart.svelte';
  import FilterBar from '$lib/components/FilterBar.svelte';

  let loading = $state(true);

  // Demo data
  const eventsOverTime = [
    { label: 'Jan', value: 12400 }, { label: 'Feb', value: 18200 },
    { label: 'Mar', value: 15800 }, { label: 'Apr', value: 22100 },
    { label: 'May', value: 28900 }, { label: 'Jun', value: 31500 },
    { label: 'Jul', value: 27300 }, { label: 'Aug', value: 34800 },
  ];

  const funnelSteps = [
    { label: 'View Product',   value: 84200 },
    { label: 'Add to Cart',    value: 31600 },
    { label: 'Checkout Start', value: 18900 },
    { label: 'Purchase',       value: 11300 },
  ];

  const filters = [
    { key: 'period', label: 'Time Period', options: ['Last 7 days', 'Last 30 days', 'Last 90 days', 'This year'] },
    { key: 'category', label: 'Category', options: ['All', 'Electronics', 'Apparel', 'Home & Garden', 'Sports'] },
    { key: 'source', label: 'Traffic Source', options: ['All', 'Organic', 'Paid', 'Email', 'Social'] },
  ];

  let activeFilters = $state({});

  onMount(async () => {
    try {
      const [ds, db] = await Promise.all([
        api.getDataSources().catch(() => []),
        api.getDashboards().catch(() => []),
      ]);
      dataSources.set(ds);
      dashboards.set(db);
    } finally {
      loading = false;
    }
  });
</script>

<svelte:head><title>Dashboard — Vantage</title></svelte:head>

<div class="p-6 space-y-6">
  <!-- Header -->
  <div class="flex items-center justify-between">
    <div>
      <h1 class="text-xl font-bold text-white">Dashboard</h1>
      <p class="text-slate-400 text-sm mt-0.5">Your analytics overview</p>
    </div>
    <button class="bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-medium px-4 py-2 rounded-lg transition-colors">
      + New Dashboard
    </button>
  </div>

  <!-- Filters -->
  <FilterBar {filters} on:change={(e) => (activeFilters = e.detail)} />

  <!-- Stat Cards -->
  <div class="grid grid-cols-2 lg:grid-cols-4 gap-4">
    <StatCard title="Total Events" value="284,920" change={12.4} icon="⚡" color="indigo" />
    <StatCard title="Active Sources" value={$dataSources.length || 4} change={0} icon="🗄️" color="green" />
    <StatCard title="Dashboards" value={$dashboards.length || 7} change={2.1} icon="📊" color="slate" />
    <StatCard title="Est. Revenue" value="$48,320" change={-3.2} icon="💰" color="green" />
  </div>

  <!-- Charts Row -->
  <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
    <AreaChart data={eventsOverTime} title="Events Over Time" color="#6366f1" />
    <FunnelChart steps={funnelSteps} title="E-commerce Conversion Funnel" />
  </div>

  <!-- Recent Dashboards -->
  {#if !loading && $dashboards.length > 0}
    <div class="bg-slate-900 border border-slate-700 rounded-xl p-4">
      <h2 class="text-sm font-semibold text-slate-300 mb-3">Recent Dashboards</h2>
      <div class="divide-y divide-slate-700">
        {#each $dashboards.slice(0, 5) as db}
          <a href="/app/dashboards/{db.id}" class="flex items-center justify-between py-3 hover:bg-slate-800 px-2 rounded transition-colors">
            <span class="text-white text-sm">{db.name}</span>
            <span class="text-slate-500 text-xs">{new Date(db.updated_at).toLocaleDateString()}</span>
          </a>
        {/each}
      </div>
    </div>
  {/if}
</div>
