<script>
  import { onMount } from 'svelte';
  import { dataSources, notify } from '$lib/stores.js';
  import { api } from '$lib/api.js';

  let loading = $state(true);
  let showModal = $state(false);
  let submitting = $state(false);

  let form = $state({ name: '', source_type: 'csv', config: {} });

  const statusColors = {
    active:  'bg-green-600/20 text-green-400 border-green-500/30',
    error:   'bg-red-600/20 text-red-400 border-red-500/30',
    syncing: 'bg-yellow-600/20 text-yellow-400 border-yellow-500/30',
  };

  const typeIcons = { csv: '📄', api: '🔌', webhook: '🪝', database: '🗄️' };

  onMount(async () => {
    try {
      const sources = await api.getDataSources();
      dataSources.set(sources);
    } catch (e) {
      notify('Failed to load data sources', 'error');
    } finally {
      loading = false;
    }
  });

  async function handleCreate(e) {
    e.preventDefault();
    submitting = true;
    try {
      const created = await api.createDataSource(form);
      dataSources.update((ds) => [created, ...ds]);
      notify(`Data source "${created.name}" created`, 'success');
      showModal = false;
      form = { name: '', source_type: 'csv', config: {} };
    } catch (err) {
      notify(err.message, 'error');
    } finally {
      submitting = false;
    }
  }

  async function handleDelete(id, name) {
    if (!confirm(`Delete "${name}"?`)) return;
    try {
      await api.deleteDataSource(id);
      dataSources.update((ds) => ds.filter((s) => s.id !== id));
      notify(`Deleted "${name}"`, 'success');
    } catch (err) {
      notify(err.message, 'error');
    }
  }
</script>

<svelte:head><title>Data Sources — Vantage</title></svelte:head>

<div class="p-6 space-y-6">
  <!-- Header -->
  <div class="flex items-center justify-between">
    <div>
      <h1 class="text-xl font-bold text-white">Data Sources</h1>
      <p class="text-slate-400 text-sm mt-0.5">Connect and manage your data integrations</p>
    </div>
    <button
      onclick={() => (showModal = true)}
      class="bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-medium px-4 py-2 rounded-lg transition-colors"
    >
      + Add Data Source
    </button>
  </div>

  <!-- Table -->
  <div class="bg-slate-900 border border-slate-700 rounded-xl overflow-hidden">
    {#if loading}
      <div class="p-8 text-center text-slate-400">Loading…</div>
    {:else if $dataSources.length === 0}
      <div class="p-12 text-center">
        <p class="text-slate-400 text-lg mb-2">No data sources yet</p>
        <p class="text-slate-500 text-sm">Connect your first data source to start building dashboards.</p>
      </div>
    {:else}
      <table class="w-full text-sm" aria-label="Data sources list">
        <thead class="border-b border-slate-700 bg-slate-800/50">
          <tr>
            <th class="text-left px-4 py-3 text-slate-400 font-medium">Name</th>
            <th class="text-left px-4 py-3 text-slate-400 font-medium">Type</th>
            <th class="text-left px-4 py-3 text-slate-400 font-medium">Status</th>
            <th class="text-left px-4 py-3 text-slate-400 font-medium">Last Synced</th>
            <th class="text-right px-4 py-3 text-slate-400 font-medium">Actions</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-slate-800">
          {#each $dataSources as source}
            <tr class="hover:bg-slate-800/50 transition-colors">
              <td class="px-4 py-3 text-white font-medium">
                <span aria-hidden="true">{typeIcons[source.source_type] ?? '📦'}</span>
                {source.name}
              </td>
              <td class="px-4 py-3 text-slate-300 capitalize">{source.source_type}</td>
              <td class="px-4 py-3">
                <span class="inline-flex items-center px-2 py-0.5 rounded-full text-xs border {statusColors[source.status] ?? statusColors.active}">
                  {source.status}
                </span>
              </td>
              <td class="px-4 py-3 text-slate-400">
                {source.last_synced_at ? new Date(source.last_synced_at).toLocaleString() : 'Never'}
              </td>
              <td class="px-4 py-3 text-right">
                <button
                  onclick={() => handleDelete(source.id, source.name)}
                  class="text-slate-500 hover:text-red-400 text-xs transition-colors"
                  aria-label="Delete {source.name}"
                >
                  Delete
                </button>
              </td>
            </tr>
          {/each}
        </tbody>
      </table>
    {/if}
  </div>
</div>

<!-- Add Data Source Modal -->
{#if showModal}
  <div
    class="fixed inset-0 bg-black/60 flex items-center justify-center z-50 px-4"
    role="dialog"
    aria-modal="true"
    aria-labelledby="modal-title"
  >
    <div class="bg-slate-900 border border-slate-700 rounded-2xl p-6 w-full max-w-md shadow-2xl">
      <h2 id="modal-title" class="text-lg font-semibold text-white mb-4">Add Data Source</h2>

      <form onsubmit={handleCreate} class="space-y-4">
        <div>
          <label for="ds-name" class="block text-sm font-medium text-slate-300 mb-1">Name</label>
          <input
            id="ds-name" type="text" bind:value={form.name} required
            placeholder="e.g. Shopify Sales Data"
            class="w-full bg-slate-800 border border-slate-600 text-white rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
        </div>

        <div>
          <label for="ds-type" class="block text-sm font-medium text-slate-300 mb-1">Type</label>
          <select
            id="ds-type" bind:value={form.source_type}
            class="w-full bg-slate-800 border border-slate-600 text-white rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
          >
            <option value="csv">CSV Upload</option>
            <option value="api">REST API</option>
            <option value="webhook">Webhook</option>
            <option value="database">Database</option>
          </select>
        </div>

        <div class="flex gap-3 pt-2">
          <button
            type="button"
            onclick={() => (showModal = false)}
            class="flex-1 bg-slate-700 hover:bg-slate-600 text-white text-sm font-medium py-2 rounded-lg transition-colors"
          >
            Cancel
          </button>
          <button
            type="submit"
            disabled={submitting}
            class="flex-1 bg-indigo-600 hover:bg-indigo-700 disabled:opacity-60 text-white text-sm font-medium py-2 rounded-lg transition-colors"
          >
            {submitting ? 'Creating…' : 'Create'}
          </button>
        </div>
      </form>
    </div>
  </div>
{/if}
