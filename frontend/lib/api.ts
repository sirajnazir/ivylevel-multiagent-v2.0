"""API client for backend"""

import axios from 'axios'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

const client = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

export async function sendMessage(studentId: string, message: string) {
  const response = await client.post('/api/assessment/message', {
    student_id: studentId,
    message: message,
  })
  return response.data
}

export async function getAssessmentStatus(studentId: string) {
  const response = await client.get(`/api/assessment/status/${studentId}`)
  return response.data
}
