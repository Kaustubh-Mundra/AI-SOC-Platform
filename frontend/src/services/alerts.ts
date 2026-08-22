import api from './api';
import type { Alert } from '../types';

export const alertsService = {
  async getAlerts(): Promise<Alert[]> {
    const response = await api.get<Alert[]>('/api/v1/alerts/');
    return response.data;
  },

  async getAlert(id: number): Promise<Alert> {
    const response = await api.get<Alert>(`/api/v1/alerts/${id}`);
    return response.data;
  },
};
