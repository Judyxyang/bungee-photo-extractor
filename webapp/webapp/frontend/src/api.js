import axios from 'axios'

const BASE = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'
const api = axios.create({ baseURL: BASE })

export async function startExtraction(formData) {
  const res = await api.post('/api/extract', formData)
  return res.data
}

export async function getJobStatus(jobId) {
  const res = await api.get('/api/job/' + jobId)
  return res.data
}

export async function getPhotos(jobId) {
  const res = await api.get('/api/photos/' + jobId)
  return res.data
}

export function photoUrl(jobId, filename) {
  return BASE + '/api/photo/' + jobId + '/' + filename
}

export function albumDownloadUrl(jobId) {
  return BASE + '/api/album/' + jobId + '/download'
}

export async function sendEmail(jobId, email) {
  const fd = new FormData()
  fd.append('customer_email', email)
  const res = await api.post('/api/email/' + jobId, fd)
  return res.data
}

export async function healthCheck() {
  const res = await api.get('/health')
  return res.data
}
