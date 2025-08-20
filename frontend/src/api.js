const API_URL = import.meta.env.VITE_API_URL || '';

async function req(path, options = {}) {
  const res = await fetch(API_URL + path, {
    credentials: 'include',
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
    ...options
  });
  if (res.status === 401) throw new Error('UNAUTH');
  if (!res.ok) throw new Error(await res.text());
  if (res.status === 204) return null;
  return res.json();
}

export const api = {
  me: () => req('/me'),
  users: () => req('/users'),
  googleLogin: () => { window.location.href = API_URL + '/auth/google/login'; },
  logout: () => req('/auth/logout', { method: 'POST' }),
  register: (data) => req('/auth/register', { method: 'POST', body: JSON.stringify(data)}),
  login: (data) => req('/auth/login', { method: 'POST', body: JSON.stringify(data)}),

  tasks: {
    list: (params = {}) => {
      const qs = new URLSearchParams(params).toString();
      return req('/tasks' + (qs ? '?' + qs : ''));
    },
    create: (data) => req('/tasks', { method: 'POST', body: JSON.stringify(data) }),
    update: (id, data) => req(`/tasks/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
    remove: (id) => req(`/tasks/${id}`, { method: 'DELETE' }),
    get: (id) => req(`/tasks/${id}`),
    comments: {
      list: (id) => req(`/tasks/${id}/comments`),
      add: (id, content) => req(`/tasks/${id}/comments`, { method: 'POST', body: JSON.stringify({ content }) }),
    }
  },
  notifications: {
    list: () => req('/notifications'),
    read: (id) => req(`/notifications/${id}/read`, { method: 'POST' })
  }
}
