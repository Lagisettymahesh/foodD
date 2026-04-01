import React, { useEffect, useState } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { dashboardService } from '../services/apiService';
import { Package, CheckCircle, Clock, AlertTriangle, Activity } from 'lucide-react';

const Dashboard = () => {
  const { userProfile } = useAuth();
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchStats = async () => {
      try {
        if (userProfile) {
          const res = await dashboardService.getStats(userProfile.role);
          setStats(res.data);
        }
      } catch (error) {
        console.error("Error fetching stats:", error);
      } finally {
        setLoading(false);
      }
    };

    fetchStats();
  }, [userProfile]);

  if (loading) return <div>Loading dashboard...</div>;
  if (!userProfile) return null;

  const isRestaurant = userProfile.role === 'restaurant';

  return (
    <div>
      <div style={{ marginBottom: '2rem' }}>
        <h1 style={{ color: 'var(--text-main)' }}>Welcome back, {userProfile.name}</h1>
        <p style={{ color: 'var(--text-light)' }}>Here is your {isRestaurant ? 'restaurant' : 'NGO'} activity overview.</p>
      </div>

      <div style={styles.grid}>
        {/* Stat Cards based on role */}
        {isRestaurant ? (
          <>
            <StatCard title="Active Listings" value={stats?.active_listings || 0} icon={<Package size={24} />} color="var(--primary)" />
            <StatCard title="Pending Requests" value={stats?.pending_requests || 0} icon={<Clock size={24} />} color="var(--warning)" />
            <StatCard title="Completed Donations" value={stats?.completed_donations || 0} icon={<CheckCircle size={24} />} color="var(--success)" />
            <StatCard title="Total Food Listed" value={stats?.total_listings || 0} icon={<Activity size={24} />} color="var(--secondary)" />
          </>
        ) : (
          <>
            <StatCard title="Pending Requests" value={stats?.pending_requests || 0} icon={<Clock size={24} />} color="var(--warning)" />
            <StatCard title="Accepted Pickups" value={stats?.accepted_requests || 0} icon={<CheckCircle size={24} />} color="var(--success)" />
            <StatCard title="Completed Pickups" value={stats?.completed_pickups || 0} icon={<Package size={24} />} color="var(--primary)" />
            <StatCard title="Rejected Requests" value={stats?.rejected_requests || 0} icon={<AlertTriangle size={24} />} color="var(--danger)" />
          </>
        )}
      </div>

      <div className="glass-card" style={{ marginTop: '2rem', padding: '1.5rem' }}>
        <h3>Recent Activity</h3>
        <p style={{ color: 'var(--text-light)', marginTop: '1rem' }}>Activity logs will appear here soon...</p>
      </div>
    </div>
  );
};

const StatCard = ({ title, value, icon, color }) => (
  <div className="glass-card" style={styles.card}>
    <div style={{ ...styles.iconContainer, backgroundColor: `${color}15`, color: color }}>
      {icon}
    </div>
    <div>
      <p style={styles.cardTitle}>{title}</p>
      <h2 style={styles.cardValue}>{value}</h2>
    </div>
  </div>
);

const styles = {
  grid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))',
    gap: '1.5rem'
  },
  card: {
    padding: '1.5rem',
    display: 'flex',
    alignItems: 'center',
    gap: '1.25rem'
  },
  iconContainer: {
    width: '3.5rem',
    height: '3.5rem',
    borderRadius: 'var(--radius)',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center'
  },
  cardTitle: {
    fontSize: '0.9rem',
    color: 'var(--text-light)',
    marginBottom: '0.25rem'
  },
  cardValue: {
    fontSize: '1.75rem',
    color: 'var(--text-main)',
    lineHeight: 1
  }
};

export default Dashboard;
