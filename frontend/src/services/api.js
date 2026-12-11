const DEFAULT_API_BASE = import.meta.env.DEV
  ? 'http://127.0.0.1:8000/api'
  : '/api'
const API_BASE = (import.meta.env.VITE_API_BASE_URL || DEFAULT_API_BASE).replace(/\/$/, '')

async function decode(response) {
  const data = await response.json().catch(() => null)
  if (!response.ok) {
    const detail = data?.detail
      || Object.entries(data || {}).map(([key, value]) => `${key}: ${Array.isArray(value) ? value.join(', ') : value}`).join(' ')
      || `Request failed (${response.status}).`
    throw new Error(detail)
  }
  return data
}

function headersFor(body, authenticated) {
  const headers = { Accept: 'application/json' }
  if (body !== undefined) headers['Content-Type'] = 'application/json'
  const token = localStorage.getItem('smartbiz.access')
  if (authenticated && token) headers.Authorization = `Bearer ${token}`
  return headers
}

export async function apiRequest(path, { method = 'GET', body, authenticated = true } = {}) {
  const url = `${API_BASE}${path}`
  const options = {
    method,
    headers: headersFor(body, authenticated),
    ...(body === undefined ? {} : { body: JSON.stringify(body) }),
  }
  let response = await fetch(url, options)

  if (response.status === 401 && authenticated && !path.includes('/auth/token/refresh/')) {
    const refresh = localStorage.getItem('smartbiz.refresh')
    if (refresh) {
      const refreshed = await fetch(`${API_BASE}/auth/token/refresh/`, {
        method: 'POST',
        headers: { Accept: 'application/json', 'Content-Type': 'application/json' },
        body: JSON.stringify({ refresh }),
      })
      if (refreshed.ok) {
        const tokens = await refreshed.json()
        localStorage.setItem('smartbiz.access', tokens.access)
        options.headers = headersFor(body, authenticated)
        response = await fetch(url, options)
      }
    }
  }

  if (response.status === 204) return null
  return decode(response)
}
