import React, { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import { incidentsService } from '../services/incidents';
import { useAuth } from '../context/AuthContext';
import type { Incident } from '../types';

const IncidentDetails: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const [incident, setIncident] = useState<Incident | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [updating, setUpdating] = useState(false);
  const { user } = useAuth();

  const canUpdate = user?.role === 'admin' || user?.role === 'analyst';

  useEffect(() => {
    const fetchIncident = async () => {
      if (!id) return;
      
      try {
        const data = await incidentsService.getIncident(parseInt(id));
        setIncident(data);
      } catch (err: any) {
        setError('Failed to load incident details');
      } finally {
        setLoading(false);
      }
    };

    fetchIncident();
  }, [id]);

  const handleStatusUpdate = async (newStatus: string) => {
    if (!id || !canUpdate) return;
    
    setUpdating(true);
    try {
      const updated = await incidentsService.updateIncidentStatus(parseInt(id), newStatus);
      setIncident(updated);
    } catch (err: any) {
      setError('Failed to update incident status');
    } finally {
      setUpdating(false);
    }
  };

  if (loading) return <div className="loading">Loading incident details...</div>;
  if (error) return <div className="error">{error}</div>;
  if (!incident) return <div className="error">Incident not found</div>;

  return (
    <div className="page">
      <div className="page-header">
        <h1>Incident Details</h1>
        <span className={`severity-badge ${incident.severity} large`}>
          {incident.severity}
        </span>
      </div>

      <div className="details-grid">
        <div className="detail-card">
          <h2>Incident Information</h2>
          <div className="detail-row">
            <span className="label">ID:</span>
            <span className="value">{incident.id}</span>
          </div>
          <div className="detail-row">
            <span className="label">Title:</span>
            <span className="value">{incident.title}</span>
          </div>
          <div className="detail-row">
            <span className="label">Description:</span>
            <span className="value">{incident.description || 'No description'}</span>
          </div>
          <div className="detail-row">
            <span className="label">Alert ID:</span>
            <span className="value">{incident.alert_id}</span>
          </div>
          <div className="detail-row">
            <span className="label">Created:</span>
            <span className="value">{new Date(incident.created_at).toLocaleString()}</span>
          </div>
          <div className="detail-row">
            <span className="label">Resolved:</span>
            <span className="value">
              {incident.resolved_at ? new Date(incident.resolved_at).toLocaleString() : 'Not resolved'}
            </span>
          </div>
        </div>

        {canUpdate && (
          <div className="detail-card">
            <h2>Update Status</h2>
            <div className="status-actions">
              <button
                onClick={() => handleStatusUpdate('open')}
                disabled={updating || incident.status === 'open'}
                className={`status-button ${incident.status === 'open' ? 'active' : ''}`}
              >
                Open
              </button>
              <button
                onClick={() => handleStatusUpdate('investigating')}
                disabled={updating || incident.status === 'investigating'}
                className={`status-button ${incident.status === 'investigating' ? 'active' : ''}`}
              >
                Investigating
              </button>
              <button
                onClick={() => handleStatusUpdate('resolved')}
                disabled={updating || incident.status === 'resolved'}
                className={`status-button ${incident.status === 'resolved' ? 'active' : ''}`}
              >
                Resolved
              </button>
            </div>
            {updating && <div className="loading">Updating...</div>}
          </div>
        )}
      </div>
    </div>
  );
};

export default IncidentDetails;
