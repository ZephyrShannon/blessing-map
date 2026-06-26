import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  withCredentials: true
})

api.interceptors.response.use(
  response => response,
  error => {
    return Promise.reject(error)
  }
)

export const authApi = {
  register: (data) => api.post('/auth/register', data),
  verifyEmail: (token) => api.get('/auth/verify-email', { params: { token } }),
  login: (data) => api.post('/auth/login', data),
  getWechatUrl: () => api.get('/auth/wechat/url'),
  logout: () => api.post('/auth/logout'),
  getCurrentUser: () => api.get('/auth/me')
}

export const userApi = {
  updateUser: (data) => api.put('/users/me', data)
}

export const addressApi = {
  create: (data) => api.post('/addresses', data),
  list: () => api.get('/addresses'),
  listPublic: () => api.get('/addresses/public'),
  get: (id) => api.get(`/addresses/${id}`),
  update: (id, data) => api.put(`/addresses/${id}`, data),
  delete: (id) => api.delete(`/addresses/${id}`)
}

export const personApi = {
  create: (addressId, data) => api.post(`/addresses/${addressId}/persons`, data),
  list: (addressId) => api.get(`/addresses/${addressId}/persons`),
  delete: (id) => api.delete(`/persons/${id}`)
}

export const blessingApi = {
  create: (personId, data) => api.post(`/persons/${personId}/blessings`, data),
  list: (personId) => api.get(`/persons/${personId}/blessings`),
  like: (id) => api.post(`/blessings/${id}/like`),
  createReply: (id, data) => api.post(`/blessings/${id}/replies`, data),
  listReplies: (id) => api.get(`/blessings/${id}/replies`)
}

export default api
