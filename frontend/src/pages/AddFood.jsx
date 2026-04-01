import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { foodService } from '../services/apiService';
import { Box, Clock, LayoutList } from 'lucide-react';

const AddFood = () => {
  const [formData, setFormData] = useState({
    food_name: '',
    quantity: '',
    quantity_unit: 'servings',
    food_type: 'veg',
    category: 'cooked',
    expiry_time: '',
    description: ''
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const navigate = useNavigate();

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      await foodService.addFood({
        ...formData,
        expiry_time: new Date(formData.expiry_time).toISOString()
      });
      navigate('/dashboard');
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to post food');
    } finally {
      setLoading(false);
    }
  };

  // Get current datetime string for min attribute in datetime-local input
  const minDateTime = new Date();
  minDateTime.setMinutes(minDateTime.getMinutes() - minDateTime.getTimezoneOffset());
  const minDateTimeStr = minDateTime.toISOString().slice(0, 16);

  return (
    <div style={{ maxWidth: '700px', margin: '0 auto' }}>
      <div className="glass-card" style={{ padding: '2.5rem' }}>
        <h2 style={{ marginBottom: '0.5rem' }}>Post Surplus Food</h2>
        <p style={{ color: 'var(--text-light)', marginBottom: '2rem' }}>Distribute your surplus to nearby NGOs</p>
        
        {error && <div style={{ color: 'red', marginBottom: '1rem', padding: '1rem', background: 'rgba(255,0,0,0.1)', borderRadius: '8px' }}>{error}</div>}

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label className="form-label">Food Item Name</label>
            <input type="text" name="food_name" className="form-control" value={formData.food_name} onChange={handleChange} required placeholder="e.g. Baked Pasta, Rice, etc..." />
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem', marginBottom: '1.5rem' }}>
            <div>
              <label className="form-label">Quantity</label>
              <div style={{ display: 'flex', gap: '0.5rem' }}>
                <input type="number" name="quantity" className="form-control" min="1" value={formData.quantity} onChange={handleChange} required placeholder="10" />
                <select name="quantity_unit" className="form-control" value={formData.quantity_unit} onChange={handleChange}>
                  <option value="servings">Servings</option>
                  <option value="kg">Kg</option>
                  <option value="liters">Liters</option>
                  <option value="items">Items</option>
                </select>
              </div>
            </div>

            <div>
              <label className="form-label">Expiry / Best Before Time</label>
              <input type="datetime-local" name="expiry_time" className="form-control" min={minDateTimeStr} value={formData.expiry_time} onChange={handleChange} required />
            </div>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem', marginBottom: '1.5rem' }}>
            <div>
              <label className="form-label">Dietary Type</label>
              <select name="food_type" className="form-control" value={formData.food_type} onChange={handleChange}>
                <option value="veg">Vegetarian</option>
                <option value="non-veg">Non-Vegetarian</option>
                <option value="vegan">Vegan</option>
              </select>
            </div>
            
            <div>
              <label className="form-label">Category</label>
              <select name="category" className="form-control" value={formData.category} onChange={handleChange}>
                <option value="cooked">Cooked Food</option>
                <option value="raw">Raw Materials / Produce</option>
                <option value="packaged">Packaged</option>
                <option value="bakery">Bakery & Pastries</option>
              </select>
            </div>
          </div>

          <div className="form-group">
            <label className="form-label">Description / Special Notes</label>
            <textarea name="description" className="form-control" rows="3" value={formData.description} onChange={handleChange} placeholder="Any specific details, storage conditions, or pickup instructions..."></textarea>
          </div>

          <button type="submit" className="btn btn-primary" style={{ width: '100%' }} disabled={loading}>
            {loading ? 'Posting...' : 'Post Food Listing'}
          </button>
        </form>
      </div>
    </div>
  );
};

export default AddFood;
