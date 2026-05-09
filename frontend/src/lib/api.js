const BASE = '/api';

function getOrgId() {
  if (typeof localStorage !== 'undefined') {
    return localStorage.getItem('vantage_org_id') || '';
  }
  return '';
}

function getToken() {
  if (typeof localStorage !== 'undefined') {
    return localStorage.getItem('vantage_token') || '';
  }
  return '';
}

async function request(method, path, body = null) {
  const headers = {
    'Content-Type': 'application/json',
    'X-Org-ID': getOrgId(),
  };
  const token = getToken();
  if (token && token !== 'session') {
    headers['Authorization'] = `Bearer ${token}`;
  }

  const opts = { method, headers, credentials: 'include' };
  if (body) opts.body = JSON.stringify(body);

  const res = await fetch(`${BASE}${path}`, opts);
  if (!res.ok) {
    const err = await res.json().catch(() => ({ error: res.statusText }));
    throw new Error(err.detail || err.error || `HTTP ${res.status}`);
  }
  if (res.status === 204) return null;
  return res.json();
}

export const api = {
  // Auth
  login: (email, password) => request('POST', '/auth/login', { email, password }),
  logout: () => request('POST', '/auth/logout'),
  me: () => request('GET', '/auth/me'),

  // Data Sources
  getDataSources: () => request('GET', '/data-sources/'),
  createDataSource: (data) => request('POST', '/data-sources/', data),
  getDataSource: (id) => request('GET', `/data-sources/${id}`),
  deleteDataSource: (id) => request('DELETE', `/data-sources/${id}`),

  // Dashboards
  getDashboards: () => request('GET', '/dashboards/'),
  createDashboard: (data) => request('POST', '/dashboards/', data),
  getDashboardById: (id) => request('GET', `/dashboards/${id}`),
  getWidgets: (dashboardId) => request('GET', `/dashboards/${dashboardId}/widgets`),
  addWidget: (dashboardId, data) => request('POST', `/dashboards/${dashboardId}/widgets`, data),

  // Analytics
  executeQuery: (sql, params = [], useCache = true) =>
    request('POST', '/analytics/execute-query', { sql, params, use_cache: useCache }),
};
