import React, { useEffect, useState } from 'react';
import { dashboardService } from '../services/apiService';
import { Bell, CheckSquare, AlertTriangle, ShieldAlert } from 'lucide-react';

const Notifications = () => {
  const [notifications, setNotifications] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchNotifications();
  }, []);

  const fetchNotifications = async () => {
    try {
      const res = await dashboardService.getNotifications();
      setNotifications(res.data.notifications || []);
    } catch (error) {
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const markAsRead = async (id) => {
    try {
      await dashboardService.markNotificationRead(id);
      fetchNotifications();
    } catch (err) {
      console.error('Failed to mark read', err);
    }
  };

  return (
    <div style={{ maxWidth: '800px', margin: '0 auto' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem' }}>
        <div>
          <h2 style={{ color: 'var(--text-main)' }}>Alerts & Notifications</h2>
          <p style={{ color: 'var(--text-light)' }}>Stay updated on your requests and IoT warnings</p>
        </div>
        <button onClick={() => dashboardService.getNotifications()} className="btn btn-outline" style={{ padding: '0.5rem 1rem' }}>
          Refresh
        </button>
      </div>

      {loading ? (
        <p>Loading notifications...</p>
      ) : notifications.length === 0 ? (
        <div className="glass-card" style={{ padding: '3rem', textAlign: 'center', color: 'var(--text-light)' }}>
          <Bell size={48} style={{ marginBottom: '1rem', opacity: 0.5 }} />
          <h3>No notifications yet</h3>
          <p>You're all caught up!</p>
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          {notifications.map(notif => (
            <div 
              key={notif.id} 
              className="glass-card" 
              style={{ 
                padding: '1.5rem', 
                display: 'flex', 
                gap: '1rem',
                borderLeft: notif.type === 'food_quality_alert' ? '4px solid var(--danger)' : `4px solid ${notif.read ? 'transparent' : 'var(--primary)'}`,
                backgroundColor: notif.read ? 'rgba(255,255,255,0.5)' : 'rgba(255,255,255,0.9)'
              }}
            >
              <div style={{ color: notif.type === 'food_quality_alert' ? 'var(--danger)' : 'var(--primary)', marginTop: '0.2rem' }}>
                {notif.type === 'food_quality_alert' ? <ShieldAlert size={24} /> : 
                 notif.type.includes('accept') ? <CheckSquare size={24} /> : 
                 notif.type.includes('reject') ? <AlertTriangle size={24} /> : 
                 <Bell size={24} />}
              </div>
              
              <div style={{ flex: 1 }}>
                <p style={{ fontSize: '1.05rem', color: 'var(--text-main)', marginBottom: '0.25rem' }}>
                  {notif.message}
                </p>
                <p style={{ fontSize: '0.85rem', color: 'var(--text-light)' }}>
                  {new Date(notif.created_at).toLocaleString()}
                </p>
              </div>

              {!notif.read && (
                <button onClick={() => markAsRead(notif.id)} className="btn btn-outline" style={{ padding: '0.4rem 0.8rem', height: 'fit-content' }}>
                  Mark Read
                </button>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default Notifications;
