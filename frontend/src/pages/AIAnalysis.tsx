import React, { useEffect, useState } from 'react';
import { aiService } from '../services/ai';
import type { AIAnalysis } from '../types';

const AIAnalysisPage: React.FC = () => {
  const [analyses, setAnalyses] = useState<AIAnalysis[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchAnalyses = async () => {
      try {
        const data = await aiService.getAIAnalyses();
        setAnalyses(data);
      } catch (err: any) {
        setError('Failed to load AI analyses');
      } finally {
        setLoading(false);
      }
    };

    fetchAnalyses();
  }, []);

  if (loading) return <div className="loading">Loading AI analyses...</div>;
  if (error) return <div className="error">{error}</div>;

  return (
    <div className="page">
      <div className="page-header">
        <h1>AI Analysis Results</h1>
        <p>Machine learning-powered threat analysis</p>
      </div>

      {analyses.length === 0 ? (
        <div className="empty-state">No AI analyses available</div>
      ) : (
        <div className="analyses-grid">
          {analyses.map((analysis) => (
            <div key={analysis.id} className="analysis-card">
              <div className="analysis-header">
                <h3>{analysis.classification}</h3>
                <div className="confidence-badge">
                  {(analysis.confidence * 100).toFixed(1)}% confidence
                </div>
              </div>
              <div className="analysis-body">
                {analysis.explanation && (
                  <div className="analysis-section">
                    <h4>Explanation</h4>
                    <p>{analysis.explanation}</p>
                  </div>
                )}
                {analysis.recommended_action && (
                  <div className="analysis-section">
                    <h4>Recommended Action</h4>
                    <p>{analysis.recommended_action}</p>
                  </div>
                )}
              </div>
              <div className="analysis-footer">
                <span className="analysis-date">
                  {new Date(analysis.created_at).toLocaleString()}
                </span>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default AIAnalysisPage;
