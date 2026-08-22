import api from './api';
import type { LoginCredentials, RegisterData, LoginResponse, User } from '../types';

export const authService = {
  async login(credentials: LoginCredentials): Promise<LoginResponse> {
    const formData = new URLSearchParams();
    formData.append('username', credentials.username);
    formData.append('password', credentials.password);

    const response = await api.post<LoginResponse>('/auth/login', formData, {
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
    });
    return response.data;
  },

  async register(data: RegisterData): Promise<User> {
    const response = await api.post<User>('/auth/register', data);
    return response.data;
  },

  async getCurrentUser(): Promise<User> {
    // This would require a backend endpoint to get current user info
    // For now, we'll decode the JWT token
    const token = localStorage.getItem('token');
    if (!token) {
      throw new Error('No token found');
    }

    // Decode JWT payload (base64)
    const payload = JSON.parse(atob(token.split('.')[1]));
    
    // Return user info from token
    return {
      id: parseInt(payload.sub),
      username: '', // Would need to be stored separately
      email: '', // Would need to be stored separately
      role: payload.role,
      is_active: true,
      created_at: '',
    };
  },
};
