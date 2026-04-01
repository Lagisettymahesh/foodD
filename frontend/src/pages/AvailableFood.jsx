import React, { useState, useEffect } from 'react';
import { foodService, bookingService } from '../services/apiService';
import { MapPin, Clock, Search, Map as MapIcon, ShieldCheck, ShieldAlert } from 'lucide-react';

const AvailableFood = () => {
  const [foods, setFoods] = useState([]);
  const [loading, setLoading] = useState(true);
  const [requestLoading, setRequestLoading] = useState(false);
  const [filter, setFilter] = useState('all');

  useEffect(() => {
    fetchFoods();
  }, [filter]);

  const fetchFoods = async () => {
    setLoading(true);
    try {
      const res = await foodService.getAllFood({ status: 'available' });
      let listings = res.data.listings || [];
      if (filter !== 'all') {
        listings = listings.filter(item => item.food_type === filter);
      }
      setFoods(listings);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleRequest = async (foodId) => {
    try {
      setRequestLoading(true);
      await bookingService.requestFood({ food_id: foodId });
      alert('Food requested successfully! Wait for restaurant approval.');
      fetchFoods(); // Refresh list
    } catch (err) {
      alert(err.response?.data?.error || 'Failed to request food');
    } finally {
      setRequestLoading(false);
    }
  };

  const getTimeLeft = (expiry) => {
    const end = new Date(expiry);
    const now = new Date();
    const diff = end - now;
    if (diff <= 0) return 'Expired';
    const hrs = Math.floor(diff / (1000 * 60 * 60));
    const mins = Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60));
    return `${hrs}h ${mins}m left`;
  };

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem' }}>
        <div>
          <h2 style={{ color: 'var(--text-main)' }}>Available Food Near You</h2>
          <p style={{ color: 'var(--text-light)' }}>Fresh surplus ready for redistribution</p>
        </div>

        <div style={{ display: 'flex', gap: '1rem', alignItems: 'center' }}>
          <select className="form-control" value={filter} onChange={e => setFilter(e.target.value)} style={{ width: 'auto' }}>
            <option value="all">All Dietary Types</option>
            <option value="veg">Vegetarian Only</option>
            <option value="non-veg">Non-Vegetarian</option>
            <option value="vegan">Vegan</option>
          </select>
        </div>
      </div>

      {loading ? (
        <p>Loading available food...</p>
      ) : foods.length === 0 ? (
        <div className="glass-card" style={{ padding: '3rem', textAlign: 'center', color: 'var(--text-light)' }}>
          <Search size={48} style={{ marginBottom: '1rem', opacity: 0.5 }} />
          <h3>No available food matched your criteria</h3>
          <p>Please check back later or adjust your filters.</p>
        </div>
      ) : (
        <div style={styles.grid}>
          {foods.map(food => (
            <div key={food.id} className="glass-card" style={styles.card}>
              <div style={styles.cardHeader}>
                <span className={`badge ${food.quality_status === 'safe' ? 'badge-success' : 'badge-danger'}`} style={{ display: 'flex', alignItems: 'center', gap: '0.2rem' }}>
                  {food.quality_status === 'safe' ? <ShieldCheck size={14} /> : <ShieldAlert size={14} />}
                  {food.quality_status === 'safe' ? 'IoT Verified Safe' : 'Quality Warning'}
                </span>
                <span className="badge badge-warning" style={{ color: 'var(--primary)' }}>{food.food_type.toUpperCase()}</span>
              </div>
              
              <h3 style={styles.foodName}>{food.quantity} {food.quantity_unit} of {food.food_name}</h3>
              <p style={styles.restaurantName}>from <strong>{food.restaurant_name}</strong></p>

              <div style={styles.metaData}>
                <div style={styles.metaRow}>
                  <MapPin size={16} /> <span>{food.pickup_address}</span>
                </div>
                <div style={styles.metaRow}>
                  <Clock size={16} /> <span style={{ color: 'var(--primary)' }}>{getTimeLeft(food.expiry_time)}</span>
                </div>
              </div>

              {food.description && (
                <p style={styles.description}>"{food.description}"</p>
              )}

              <button 
                onClick={() => handleRequest(food.id)}
                className="btn btn-secondary" 
                style={{ width: '100%', marginTop: 'auto' }}
                disabled={requestLoading || food.quality_status === 'unsafe'}
              >
                {requestLoading ? 'Requesting...' : 'Request Pickup'}
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

const styles = {
  grid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fill, minmax(320px, 1fr))',
    gap: '1.5rem'
  },
  card: {
    padding: '1.5rem',
    display: 'flex',
    flexDirection: 'column',
    height: '100%'
  },
  cardHeader: {
    display: 'flex',
    justifyContent: 'space-between',
    marginBottom: '1rem'
  },
  foodName: {
    fontSize: '1.25rem',
    color: 'var(--text-main)',
    marginBottom: '0.25rem'
  },
  restaurantName: {
    fontSize: '0.95rem',
    color: 'var(--text-light)',
    marginBottom: '1rem'
  },
  metaData: {
    display: 'flex',
    flexDirection: 'column',
    gap: '0.5rem',
    marginBottom: '1rem',
    fontSize: '0.9rem',
    color: 'var(--text-light)'
  },
  metaRow: {
    display: 'flex',
    alignItems: 'center',
    gap: '0.5rem'
  },
  description: {
    fontSize: '0.9rem',
    fontStyle: 'italic',
    color: 'var(--text-main)',
    backgroundColor: 'rgba(0,0,0,0.02)',
    padding: '0.75rem',
    borderRadius: 'var(--radius)',
    marginBottom: '1.5rem'
  }
};

export default AvailableFood;
