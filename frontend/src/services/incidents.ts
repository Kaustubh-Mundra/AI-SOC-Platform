import api from './api';
import type { Incident } from '../types';

export const incidentsService = {
  async getIncidents(): Promise<Incident[]> {
    const response = await api.get<Incident[]>('/api/v1/incidents/');
    return response.data;
  },

  async getIncident(id: number): Promise<Incident> {
    const response = await api.get<Incident>(`/api/v1/incidents/${id}`);
    return response.data;
  },

  async updateIncidentStatus(id: number, status: string): Promise<Incident> {
    const response = await api.patch<Incident>(`/api/v1/incidents/${id}/status`, { status });
    return response.data;
  },
};
