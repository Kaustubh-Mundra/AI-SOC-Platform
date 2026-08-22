import React, { useEffect, useState } from 'react';
import { alertsService } from '../services/alerts';
import { incidentsService } from '../services/incidents';
import { eventsService } from '../services/events';
import type { Alert, Incident, Event } from '../types';

const Dashboard: React.FC = () => {
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [incidents, setIncidents] = useState<Incident[]>([]);
  const [events, setEvents] = useState<Event[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [alertsData, incidentsData, eventsData] = await Promise.all([
          alertsService.getAlerts(),
          incidentsService.getIncidents(),
          eventsService.getEvents(),
        ]);
        setAlerts(alertsData);
        setIncidents(incidentsData);
        setEvents(eventsData);
      } catch (err: any) {
        setError('Failed to load dashboard data');
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  if (loading) return <div className="loading">Loading dashboard...</div>;
  if (error) return <div className="error">{error}</div>;

  const criticalAlerts = alerts.filter(a => a.severity === 'critical').length;
  const highAlerts = alerts.filter(a => a.severity === 'high').length;
  const openIncidents = incidents.filter(i => i.status === 'open').length;
  const totalEvents = events.length;

  const recentAlerts = alerts.slice(0, 5);

  return (
    <div className="dashboard">
      <div className="dashboard-header">
        <h1>Security Operations Dashboard</h1>
        <p>Real-time security monitoring and incident response</p>
      </div>

      <div className="metrics-grid">
        <div className="metric-card critical">
          <div className="metric-value">{criticalAlerts}</div>
          <div className="metric-label">Critical Alerts</div>
        </div>
        <div className="metric-card high">
          <div className="metric-value">{highAlerts}</div>
          <div className="metric-label">High Severity Alerts</div>
        </div>
        <div className="metric-card warning">
          <div className="metric-value">{openIncidents}</div>
          <div className="metric-label">Open Incidents</div>
        </div>
        <div className="metric-card info">
          <div className="metric-value">{totalEvents}</div>
          <div className="metric-label">Total Events</div>
        </div>
      </div>

      <div className="dashboard-content">
        <div className="recent-alerts">
          <h2>Recent Alerts</h2>
          {recentAlerts.length === 0 ? (
            <div className="empty-state">No recent alerts</div>
          ) : (
            <div className="alerts-list">
              {recentAlerts.map((alert) => (
                <div key={alert.id} className={`alert-item ${alert.severity}`}>
                  <div className="alert-header">
                    <span className="alert-title">{alert.title}</span>
                    <span className={`severity-badge ${alert.severity}`}>
                      {alert.severity}
                    </span>
                  </div>
                  <div className="alert-meta">
                    <span className="alert-status">{alert.status}</span>
                    <span className="alert-time">
                      {new Date(alert.created_at).toLocaleString()}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="recent-incidents">
          <h2>Open Incidents</h2>
          {incidents.filter(i => i.status === 'open').length === 0 ? (
            <div className="empty-state">No open incidents</div>
          ) : (
            <div className="incidents-list">
              {incidents
                .filter(i => i.status === 'open')
                .slice(0, 5)
                .map((incident) => (
                  <div key={incident.id} className={`incident-item ${incident.severity}`}>
                    <div className="incident-title">{incident.title}</div>
                    <div className="incident-meta">
                      <span className={`severity-badge ${incident.severity}`}>
                        {incident.severity}
                      </span>
                      <span className="incident-time">
                        {new Date(incident.created_at).toLocaleString()}
                      </span>
                    </div>
                  </div>
                ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
