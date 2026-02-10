import axios from 'axios';

const api = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Attach auth token to every request
api.interceptors.request.use((config) => {
  if (typeof window !== 'undefined') {
    const token = localStorage.getItem('hiregenie_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
  }
  return config;
});

// Handle 401 globally
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401 && typeof window !== 'undefined') {
      localStorage.removeItem('hiregenie_token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// ─── Auth ─────────────────────────────────────────────────────────────────────

export async function register(email: string, password: string, fullName?: string) {
  const res = await api.post('/auth/register', {
    email,
    password,
    full_name: fullName,
  });
  localStorage.setItem('hiregenie_token', res.data.access_token);
  return res.data;
}

export async function login(email: string, password: string) {
  const res = await api.post('/auth/login', { email, password });
  localStorage.setItem('hiregenie_token', res.data.access_token);
  return res.data;
}

export async function getMe() {
  const res = await api.get('/auth/me');
  return res.data;
}

export function logout() {
  localStorage.removeItem('hiregenie_token');
  window.location.href = '/login';
}

// ─── Resume ───────────────────────────────────────────────────────────────────

export async function uploadResume(file: File, name?: string) {
  const formData = new FormData();
  formData.append('file', file);
  if (name) formData.append('name', name);
  const res = await api.post('/analysis/upload-resume', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return res.data;
}

export async function listResumes() {
  const res = await api.get('/analysis/resumes');
  return res.data;
}

// ─── Analysis ─────────────────────────────────────────────────────────────────

export async function startAnalysis(params: {
  resumeId: string;
  jobPostingText?: string;
  jobPostingUrl?: string;
  companyName?: string;
  jobTitle?: string;
  fullPipeline?: boolean;
}) {
  const formData = new FormData();
  formData.append('resume_id', params.resumeId);
  if (params.jobPostingText) formData.append('job_posting_text', params.jobPostingText);
  if (params.jobPostingUrl) formData.append('job_posting_url', params.jobPostingUrl);
  if (params.companyName) formData.append('company_name', params.companyName);
  if (params.jobTitle) formData.append('job_title', params.jobTitle);
  formData.append('full_pipeline', String(params.fullPipeline ?? true));
  const res = await api.post('/analysis/start', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return res.data;
}

export async function listJobs() {
  const res = await api.get('/analysis/jobs');
  return res.data;
}

export async function getJobStatus(jobId: string) {
  const res = await api.get(`/analysis/jobs/${jobId}`);
  return res.data;
}

export async function getReport(jobId: string) {
  const res = await api.get(`/analysis/report/${jobId}`);
  return res.data;
}

export default api;
