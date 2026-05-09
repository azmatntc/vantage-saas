<script>
  let { title, value, change = 0, icon = '📊', color = 'indigo' } = $props();

  const colorMap = {
    indigo: 'bg-indigo-600/20 text-indigo-400 border-indigo-500/30',
    green:  'bg-green-600/20 text-green-400 border-green-500/30',
    red:    'bg-red-600/20 text-red-400 border-red-500/30',
    slate:  'bg-slate-700/50 text-slate-300 border-slate-600/30',
  };

  const cardClass = $derived(colorMap[color] ?? colorMap.indigo);
  const isPositive = $derived(change >= 0);
</script>

<div
  class="rounded-xl border p-5 flex flex-col gap-3 {cardClass}"
  role="article"
  aria-label="{title}: {value}"
>
  <div class="flex items-center justify-between">
    <span class="text-sm font-medium opacity-80">{title}</span>
    <span class="text-2xl" aria-hidden="true">{icon}</span>
  </div>

  <div class="text-2xl font-bold tracking-tight">{value}</div>

  {#if change !== 0}
    <div class="flex items-center gap-1 text-xs">
      <span aria-hidden="true">{isPositive ? '▲' : '▼'}</span>
      <span
        class:text-green-400={isPositive}
        class:text-red-400={!isPositive}
      >
        {Math.abs(change).toFixed(1)}% vs last period
      </span>
    </div>
  {/if}
</div>
