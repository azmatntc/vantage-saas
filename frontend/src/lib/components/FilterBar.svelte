<script>
  import { createEventDispatcher } from 'svelte';

  let { filters = [] } = $props();

  const dispatch = createEventDispatcher();
  let selected = $state(Object.fromEntries(filters.map((f) => [f.key, ''])));

  function handleChange(key, value) {
    selected[key] = value;
    dispatch('change', { ...selected });
  }
</script>

<div class="flex flex-wrap gap-3 p-3 bg-slate-800/50 rounded-lg border border-slate-700" role="search" aria-label="Dashboard filters">
  {#each filters as filter}
    <div class="flex flex-col gap-1">
      <label for="filter-{filter.key}" class="text-xs font-medium text-slate-400">
        {filter.label}
      </label>
      <select
        id="filter-{filter.key}"
        class="bg-slate-700 border border-slate-600 text-slate-200 text-sm rounded-lg px-3 py-1.5 focus:ring-indigo-500 focus:border-indigo-500 outline-none"
        value={selected[filter.key]}
        onchange={(e) => handleChange(filter.key, e.target.value)}
      >
        <option value="">All</option>
        {#each filter.options as opt}
          <option value={opt.value ?? opt}>{opt.label ?? opt}</option>
        {/each}
      </select>
    </div>
  {/each}
</div>
