import axios from 'axios'

const BASE = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'
const api = axios.create({ baseURL: BASE })

export async function startExtraction(formData) {
  const res = await api.post('/api/extract', formData)
  return res.data
}

const clean = (id) => String(id).replace(/"/g, '')

export async function getJobStatus(jobId) {
  const res = await api.get('/api/job/' + clean(jobId))
  return res.data
}

export async function getPhotos(jobId) {
  const res = await api.get('/api/photos/' + clean(jobId))
  return res.data
}

export function photoUrl(jobId, filename) {
  return BASE + '/api/photo/' + clean(jobId) + '/' + filename
}

export function albumDownloadUrl(jobId) {
  return BASE + '/api/album/' + clean(jobId) + '/download'
}

export async function sendEmail(jobId, email) {
  const fd = new FormData()
  fd.append('customer_email', email)
  const res = await api.post('/api/email/' + clean(jobId), fd)
  return res.data
}

export async function healthCheck() {
  const res = await api.get('/health')
  return res.data
}
