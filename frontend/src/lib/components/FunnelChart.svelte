<script>
  let { steps = [], title = 'Funnel' } = $props();

  const max = $derived(steps[0]?.value ?? 1);

  function pct(value) {
    return Math.round((value / max) * 100);
  }

  function conversionRate(index) {
    if (index === 0 || !steps[index - 1]?.value) return null;
    return Math.round((steps[index].value / steps[index - 1].value) * 100);
  }
</script>

<div class="bg-slate-800 rounded-xl p-4 border border-slate-700" role="img" aria-label="{title} funnel chart">
  <h3 class="text-sm font-semibold text-slate-300 mb-4">{title}</h3>
  <div class="flex flex-col items-center gap-1">
    {#each steps as step, i}
      {@const width = pct(step.value)}
      {@const rate = conversionRate(i)}
      <div class="w-full flex flex-col items-center gap-1">
        {#if rate !== null}
          <span class="text-xs text-slate-500">↓ {rate}% conversion</span>
        {/if}
        <div
          class="rounded bg-indigo-600 flex items-center justify-between px-3 py-2 text-white text-sm font-medium transition-all"
          style="width: {width}%; min-width: 120px;"
        >
          <span>{step.label}</span>
          <span class="font-bold">{step.value.toLocaleString()}</span>
        </div>
      </div>
    {/each}
  </div>
</div>
