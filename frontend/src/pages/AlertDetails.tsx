import React, { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import { alertsService } from '../services/alerts';
import { aiService } from '../services/ai';
import { incidentsService } from '../services/incidents';
import type { Alert, AIAnalysis, Incident } from '../types';

const AlertDetails: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const [alert, setAlert] = useState<Alert | null>(null);
  const [aiAnalysis, setAiAnalysis] = useState<AIAnalysis | null>(null);
  const [incident, setIncident] = useState<Incident | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchData = async () => {
      if (!id) return;
      
      try {
        const [alertData, aiData] = await Promise.all([
          alertsService.getAlert(parseInt(id)),
          aiService.getAIAnalyses(),
        ]);
        
        setAlert(alertData);
        
        const relatedAnalysis = aiData.find(a => a.alert_id === parseInt(id));
        setAiAnalysis(relatedAnalysis || null);

        // Try to find related incident
        try {
          const incidents = await incidentsService.getIncidents();
          const relatedIncident = incidents.find(i => i.alert_id === parseInt(id));
          setIncident(relatedIncident || null);
        } catch {
          // Incidents might not exist or be accessible
        }
      } catch (err: any) {
        setError('Failed to load alert details');
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, [id]);

  if (loading) return <div className="loading">Loading alert details...</div>;
  if (error) return <div className="error">{error}</div>;
  if (!alert) return <div className="error">Alert not found</div>;

  return (
    <div className="page">
      <div className="page-header">
        <h1>Alert Investigation</h1>
        <span className={`severity-badge ${alert.severity} large`}>
          {alert.severity}
        </span>
      </div>

      <div className="details-grid">
        <div className="detail-card">
          <h2>Alert Information</h2>
          <div className="detail-row">
            <span className="label">ID:</span>
            <span className="value">{alert.id}</span>
          </div>
          <div className="detail-row">
            <span className="label">Title:</span>
            <span className="value">{alert.title}</span>
          </div>
          <div className="detail-row">
            <span className="label">Description:</span>
            <span className="value">{alert.description || 'No description'}</span>
          </div>
          <div className="detail-row">
            <span className="label">Status:</span>
            <span className={`status-badge ${alert.status}`}>{alert.status}</span>
          </div>
          <div className="detail-row">
            <span className="label">Created:</span>
            <span className="value">{new Date(alert.created_at).toLocaleString()}</span>
          </div>
        </div>

        {aiAnalysis && (
          <div className="detail-card ai-analysis">
            <h2>AI Analysis</h2>
            <div className="detail-row">
              <span className="label">Classification:</span>
              <span className="value">{aiAnalysis.classification}</span>
            </div>
            <div className="detail-row">
              <span className="label">Confidence:</span>
              <span className="value">{(aiAnalysis.confidence * 100).toFixed(1)}%</span>
            </div>
            <div className="detail-row">
              <span className="label">Explanation:</span>
              <span className="value">{aiAnalysis.explanation || 'No explanation'}</span>
            </div>
            <div className="detail-row">
              <span className="label">Recommended Action:</span>
              <span className="value">{aiAnalysis.recommended_action || 'No recommendation'}</span>
            </div>
          </div>
        )}

        {incident && (
          <div className="detail-card">
            <h2>Related Incident</h2>
            <div className="detail-row">
              <span className="label">Incident ID:</span>
              <span className="value">{incident.id}</span>
            </div>
            <div className="detail-row">
              <span className="label">Title:</span>
              <span className="value">{incident.title}</span>
            </div>
            <div className="detail-row">
              <span className="label">Status:</span>
              <span className={`status-badge ${incident.status}`}>{incident.status}</span>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default AlertDetails;
