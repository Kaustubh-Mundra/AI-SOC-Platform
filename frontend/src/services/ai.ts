import api from './api';
import type { AIAnalysis } from '../types';

export const aiService = {
  async getAIAnalyses(): Promise<AIAnalysis[]> {
    const response = await api.get<AIAnalysis[]>('/api/v1/ai-analysis/');
    return response.data;
  },
};
