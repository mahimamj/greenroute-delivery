// API Configuration for both development and production

const getApiBaseUrl = () => {
  // In production, use the environment variable
  if (process.env.REACT_APP_API_URL) {
    return process.env.REACT_APP_API_URL;
  }
  
  // In development, use localhost
  return 'http://localhost:5000';
};

export const API_BASE_URL = getApiBaseUrl();

// API endpoints
export const API_ENDPOINTS = {
  LOGIN: `${API_BASE_URL}/api/agent/login`,
  REGISTER: `${API_BASE_URL}/api/agent/register`,
  AGENT_LOCATIONS: (agentId) => `${API_BASE_URL}/api/agent/locations/${agentId}`,
  ASSIGN_AGENT: `${API_BASE_URL}/api/assign-agent`,
  HEALTH: `${API_BASE_URL}/health`
};

// Common fetch options
export const fetchOptions = {
  headers: {
    'Content-Type': 'application/json',
    'Accept': 'application/json'
  },
  credentials: 'include'
}; 