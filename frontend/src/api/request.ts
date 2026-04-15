import axios from 'axios'

const request = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '',
  timeout: 60000,
  headers: {
    'Content-Type': 'application/json',
  },
})

request.interceptors.response.use(
  (response) => response.data,
  (error) => {
    let message = error.message || 'Unknown error'
    const detail = error.response?.data?.detail
    if (detail) {
      if (Array.isArray(detail)) {
        message = detail.map((d: any) => d.msg || JSON.stringify(d)).join('; ')
      } else {
        message = String(detail)
      }
    }
    return Promise.reject(new Error(message))
  }
)

export default request
