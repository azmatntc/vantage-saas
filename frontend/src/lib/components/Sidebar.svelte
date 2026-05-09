<script>
  import { page } from '$app/stores';
  import { user } from '$lib/stores.js';
  import { goto } from '$app/navigation';
  import { api } from '$lib/api.js';

  let collapsed = $state(false);

  const navItems = [
    { href: '/app/dashboard',     label: 'Dashboard',     icon: '📊' },
    { href: '/app/data-sources',  label: 'Data Sources',  icon: '🗄️' },
    { href: '/app/reports',       label: 'Reports',       icon: '📈' },
    { href: '/app/settings',      label: 'Settings',      icon: '⚙️' },
  ];

  async function handleLogout() {
    await api.logout();
    user.set(null);
    goto('/login');
  }
</script>

<aside
  class="flex flex-col h-screen bg-slate-900 border-r border-slate-700 transition-all duration-200"
  class:w-64={!collapsed}
  class:w-16={collapsed}
  aria-label="Main navigation"
>
  <!-- Logo -->
  <div class="flex items-center gap-3 px-4 py-5 border-b border-slate-700">
    <span class="text-2xl" aria-hidden="true">⚡</span>
    {#if !collapsed}
      <span class="font-bold text-white text-lg tracking-tight">Vantage</span>
    {/if}
    <button
      class="ml-auto text-slate-400 hover:text-white transition-colors"
      onclick={() => (collapsed = !collapsed)}
      aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
    >
      {collapsed ? '→' : '←'}
    </button>
  </div>

  <!-- Nav Links -->
  <nav class="flex-1 px-2 py-4 space-y-1" role="navigation">
    {#each navItems as item}
      {@const isActive = $page.url.pathname.startsWith(item.href)}
      <a
        href={item.href}
        class="flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-colors"
        class:bg-indigo-600={isActive}
        class:text-white={isActive}
        class:text-slate-400={!isActive}
        class:hover:bg-slate-800={!isActive}
        class:hover:text-white={!isActive}
        aria-current={isActive ? 'page' : undefined}
      >
        <span class="text-lg flex-shrink-0" aria-hidden="true">{item.icon}</span>
        {#if !collapsed}
          <span>{item.label}</span>
        {/if}
      </a>
    {/each}
  </nav>

  <!-- User Info + Logout -->
  {#if $user}
    <div class="p-3 border-t border-slate-700">
      <div class="flex items-center gap-3">
        <div class="w-8 h-8 rounded-full bg-indigo-600 flex items-center justify-center text-white text-sm font-bold flex-shrink-0">
          {$user.email?.[0]?.toUpperCase() ?? 'U'}
        </div>
        {#if !collapsed}
          <div class="flex-1 min-w-0">
            <p class="text-white text-sm font-medium truncate">{$user.email}</p>
            <p class="text-slate-400 text-xs capitalize">{$user.role}</p>
          </div>
          <button
            onclick={handleLogout}
            class="text-slate-400 hover:text-red-400 text-sm transition-colors"
            aria-label="Log out"
          >
            ↩
          </button>
        {/if}
      </div>
    </div>
  {/if}
</aside>
