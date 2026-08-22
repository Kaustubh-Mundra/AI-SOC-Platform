import api from './api';
import type { Event } from '../types';

export const eventsService = {
  async getEvents(): Promise<Event[]> {
    const response = await api.get<Event[]>('/api/v1/events/');
    return response.data;
  },

  async getEvent(id: number): Promise<Event> {
    const response = await api.get<Event>(`/api/v1/events/${id}`);
    return response.data;
  },

  async createEvent(event: Partial<Event>): Promise<Event> {
    const response = await api.post<Event>('/api/v1/events/', event);
    return response.data;
  },
};
