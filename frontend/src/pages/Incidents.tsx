import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { incidentsService } from '../services/incidents';
import type { Incident } from '../types';

const Incidents: React.FC = () => {
  const [incidents, setIncidents] = useState<Incident[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [severityFilter, setSeverityFilter] = useState('all');
  const [statusFilter, setStatusFilter] = useState('all');
  const navigate = useNavigate();

  useEffect(() => {
    const fetchIncidents = async () => {
      try {
        const data = await incidentsService.getIncidents();
        setIncidents(data);
      } catch (err: any) {
        setError('Failed to load incidents');
      } finally {
        setLoading(false);
      }
    };

    fetchIncidents();
  }, []);

  const filteredIncidents = incidents.filter(incident => {
    const severityMatch = severityFilter === 'all' || incident.severity === severityFilter;
    const statusMatch = statusFilter === 'all' || incident.status === statusFilter;
    return severityMatch && statusMatch;
  });

  if (loading) return <div className="loading">Loading incidents...</div>;
  if (error) return <div className="error">{error}</div>;

  return (
    <div className="page">
      <div className="page-header">
        <h1>Incidents</h1>
        <div className="filters">
          <select
            value={severityFilter}
            onChange={(e) => setSeverityFilter(e.target.value)}
            className="filter-select"
          >
            <option value="all">All Severities</option>
            <option value="critical">Critical</option>
            <option value="high">High</option>
            <option value="medium">Medium</option>
            <option value="low">Low</option>
          </select>
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="filter-select"
          >
            <option value="all">All Statuses</option>
            <option value="open">Open</option>
            <option value="investigating">Investigating</option>
            <option value="resolved">Resolved</option>
          </select>
        </div>
      </div>

      {filteredIncidents.length === 0 ? (
        <div className="empty-state">No incidents found</div>
      ) : (
        <div className="data-table">
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Title</th>
                <th>Severity</th>
                <th>Status</th>
                <th>Created</th>
                <th>Resolved</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {filteredIncidents.map((incident) => (
                <tr key={incident.id}>
                  <td>{incident.id}</td>
                  <td>{incident.title}</td>
                  <td>
                    <span className={`severity-badge ${incident.severity}`}>
                      {incident.severity}
                    </span>
                  </td>
                  <td>
                    <span className={`status-badge ${incident.status}`}>
                      {incident.status}
                    </span>
                  </td>
                  <td>{new Date(incident.created_at).toLocaleString()}</td>
                  <td>{incident.resolved_at ? new Date(incident.resolved_at).toLocaleString() : '-'}</td>
                  <td>
                    <button
                      onClick={() => navigate(`/incidents/${incident.id}`)}
                      className="action-button"
                    >
                      View
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};

export default Incidents;
