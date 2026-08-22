import React, { useEffect, useState } from 'react';
import { eventsService } from '../services/events';
import type { Event } from '../types';

const Events: React.FC = () => {
  const [events, setEvents] = useState<Event[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [filter, setFilter] = useState('');

  useEffect(() => {
    const fetchEvents = async () => {
      try {
        const data = await eventsService.getEvents();
        setEvents(data);
      } catch (err: any) {
        setError('Failed to load events');
      } finally {
        setLoading(false);
      }
    };

    fetchEvents();
  }, []);

  const filteredEvents = events.filter(event =>
    event.event_type.toLowerCase().includes(filter.toLowerCase()) ||
    event.message.toLowerCase().includes(filter.toLowerCase()) ||
    (event.source_ip && event.source_ip.includes(filter))
  );

  if (loading) return <div className="loading">Loading events...</div>;
  if (error) return <div className="error">{error}</div>;

  return (
    <div className="page">
      <div className="page-header">
        <h1>Security Events</h1>
        <input
          type="text"
          placeholder="Filter events..."
          value={filter}
          onChange={(e) => setFilter(e.target.value)}
          className="filter-input"
        />
      </div>

      {filteredEvents.length === 0 ? (
        <div className="empty-state">No events found</div>
      ) : (
        <div className="data-table">
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Timestamp</th>
                <th>Type</th>
                <th>Severity</th>
                <th>Source IP</th>
                <th>Destination IP</th>
                <th>Message</th>
              </tr>
            </thead>
            <tbody>
              {filteredEvents.map((event) => (
                <tr key={event.id}>
                  <td>{event.id}</td>
                  <td>{new Date(event.timestamp).toLocaleString()}</td>
                  <td>{event.event_type}</td>
                  <td>
                    <span className={`severity-badge ${event.severity}`}>
                      {event.severity}
                    </span>
                  </td>
                  <td>{event.source_ip || '-'}</td>
                  <td>{event.destination_ip || '-'}</td>
                  <td className="message-cell">{event.message}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};

export default Events;
