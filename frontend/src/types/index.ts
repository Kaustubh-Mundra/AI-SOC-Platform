export interface User {
  id: number;
  username: string;
  email: string;
  role: 'admin' | 'analyst' | 'viewer';
  is_active: boolean;
  created_at: string;
}

export interface Event {
  id: number;
  source: string;
  event_type: string;
  severity: string;
  message: string;
  source_ip: string | null;
  destination_ip: string | null;
  timestamp: string;
}

export interface Alert {
  id: number;
  event_id: number;
  title: string;
  description: string | null;
  severity: string;
  status: string;
  created_at: string;
}

export interface AIAnalysis {
  id: number;
  alert_id: number;
  classification: string;
  confidence: number;
  explanation: string | null;
  recommended_action: string | null;
  created_at: string;
}

export interface Incident {
  id: number;
  alert_id: number;
  title: string;
  description: string | null;
  severity: string;
  status: string;
  created_at: string;
  resolved_at: string | null;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
}

export interface LoginCredentials {
  username: string;
  password: string;
}

export interface RegisterData {
  username: string;
  email: string;
  password: string;
}
