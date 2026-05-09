<script>
  import AreaChart from '$lib/components/AreaChart.svelte';
  import FilterBar from '$lib/components/FilterBar.svelte';

  const revenueData = [
    { label: 'Jan', value: 28400 }, { label: 'Feb', value: 31200 },
    { label: 'Mar', value: 27900 }, { label: 'Apr', value: 38600 },
    { label: 'May', value: 42100 }, { label: 'Jun', value: 39800 },
    { label: 'Jul', value: 47200 }, { label: 'Aug', value: 51900 },
  ];

  const filters = [
    { key: 'period', label: 'Time Period', options: ['Last 30 days', 'Last 90 days', 'Last 12 months'] },
    { key: 'metric', label: 'Metric', options: ['Revenue', 'Events', 'Users', 'Conversions'] },
  ];
</script>

<svelte:head><title>Reports — Vantage</title></svelte:head>

<div class="p-6 space-y-6">
  <div>
    <h1 class="text-xl font-bold text-white">Reports</h1>
    <p class="text-slate-400 text-sm mt-0.5">Explore your data with pre-built reports</p>
  </div>

  <FilterBar {filters} />

  <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
    <AreaChart data={revenueData} title="Revenue Over Time" color="#10b981" />
    <AreaChart data={revenueData.map(d => ({ ...d, value: Math.round(d.value / 48) }))} title="Average Order Value" color="#f59e0b" />
  </div>

  <div class="bg-slate-900 border border-slate-700 rounded-xl p-6 text-center">
    <p class="text-slate-400 text-sm">Custom SQL reports available via the <a href="/api/docs" class="text-indigo-400 hover:underline" target="_blank">API</a> or Embed SDK.</p>
  </div>
</div>
