import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { Mail, Lock, AlertCircle, User, Phone, MapPin, Building2, HandHeart } from 'lucide-react';

const Register = () => {
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    phone: '',
    password: '',
    confirmPassword: '',
    role: 'restaurant', // default role
    address: ''
  });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  
  const { register } = useAuth();
  const navigate = useNavigate();

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (formData.password !== formData.confirmPassword) {
      return setError('Passwords do not match');
    }

    try {
      setError('');
      setLoading(true);
      await register(formData.email, formData.password, {
        name: formData.name,
        phone: formData.phone,
        role: formData.role,
        location: { address: formData.address, lat: 0, lng: 0 } // Default lat/lng for simplicity initially
      });
      navigate('/login');
    } catch (err) {
      setError('Failed to create account: ' + (err.response?.data?.error || err.message));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={styles.container}>
      <div className="glass-card" style={styles.card}>
        <div style={styles.header}>
          <h2>Create Account</h2>
          <p>Join the SmartSurplus network</p>
        </div>

        {error && (
          <div style={styles.errorAlert}>
            <AlertCircle size={20} />
            <span>{error}</span>
          </div>
        )}

        <form onSubmit={handleSubmit}>
          <div style={styles.roleSelection}>
            <button
              type="button"
              style={{
                ...styles.roleBtn,
                ...(formData.role === 'restaurant' ? styles.roleBtnActive : {})
              }}
              onClick={() => setFormData({...formData, role: 'restaurant'})}
            >
              <Building2 size={24} style={{ marginBottom: '0.5rem' }} />
              Restaurant
            </button>
            <button
              type="button"
              style={{
                ...styles.roleBtn,
                ...(formData.role === 'ngo' ? styles.roleBtnActiveNGO : {})
              }}
              onClick={() => setFormData({...formData, role: 'ngo'})}
            >
              <HandHeart size={24} style={{ marginBottom: '0.5rem' }} />
              NGO
            </button>
          </div>

          <div className="form-group">
            <label className="form-label">{formData.role === 'restaurant' ? 'Restaurant / Business Name' : 'NGO Name'}</label>
            <div style={styles.inputWrapper}>
              <User size={18} style={styles.icon} />
              <input type="text" name="name" className="form-control" value={formData.name} onChange={handleChange} required style={{ paddingLeft: '2.5rem' }} placeholder="Organization Name" />
            </div>
          </div>

          <div className="form-group">
            <label className="form-label">Email Address</label>
            <div style={styles.inputWrapper}>
              <Mail size={18} style={styles.icon} />
              <input type="email" name="email" className="form-control" value={formData.email} onChange={handleChange} required style={{ paddingLeft: '2.5rem' }} placeholder="contact@org.com" />
            </div>
          </div>

          <div className="form-group">
            <label className="form-label">Phone Number</label>
            <div style={styles.inputWrapper}>
              <Phone size={18} style={styles.icon} />
              <input type="tel" name="phone" className="form-control" value={formData.phone} onChange={handleChange} required style={{ paddingLeft: '2.5rem' }} placeholder="+91 9876543210" />
            </div>
          </div>

          <div className="form-group">
            <label className="form-label">Full Address</label>
            <div style={styles.inputWrapper}>
              <MapPin size={18} style={styles.icon} />
              <input type="text" name="address" className="form-control" value={formData.address} onChange={handleChange} required style={{ paddingLeft: '2.5rem' }} placeholder="123 Main St, City, State, ZIP" />
            </div>
          </div>

          <div style={{ display: 'flex', gap: '1rem' }}>
            <div className="form-group" style={{ flex: 1 }}>
              <label className="form-label">Password</label>
              <div style={styles.inputWrapper}>
                <Lock size={18} style={styles.icon} />
                <input type="password" name="password" className="form-control" value={formData.password} onChange={handleChange} required style={{ paddingLeft: '2.5rem', fontSize:'0.9rem' }} placeholder="Min 6 chars" />
              </div>
            </div>
            <div className="form-group" style={{ flex: 1 }}>
              <label className="form-label">Confirm Password</label>
              <div style={styles.inputWrapper}>
                <Lock size={18} style={styles.icon} />
                <input type="password" name="confirmPassword" className="form-control" value={formData.confirmPassword} onChange={handleChange} required style={{ paddingLeft: '2.5rem', fontSize:'0.9rem' }} placeholder="Retype password" />
              </div>
            </div>
          </div>

          <button type="submit" className={`btn ${formData.role === 'restaurant' ? 'btn-primary' : 'btn-secondary'}`} style={{ width: '100%', marginTop: '1rem' }} disabled={loading}>
            {loading ? 'Creating Account...' : 'Sign Up as ' + (formData.role === 'restaurant' ? 'Restaurant' : 'NGO')}
          </button>
        </form>

        <div style={styles.footer}>
          <p>Already have an account? <Link to="/login" style={{ color: 'var(--primary)', fontWeight: 600 }}>Log In</Link></p>
        </div>
      </div>
    </div>
  );
};

const styles = {
  container: { display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: '80vh', padding: '2rem' },
  card: { width: '100%', maxWidth: '550px', padding: '2.5rem' },
  header: { textAlign: 'center', marginBottom: '1.5rem' },
  errorAlert: { display: 'flex', alignItems: 'center', gap: '0.5rem', backgroundColor: 'rgba(255, 59, 48, 0.1)', color: 'var(--danger)', padding: '0.75rem', borderRadius: 'var(--radius)', marginBottom: '1.5rem', fontSize: '0.9rem' },
  roleSelection: { display: 'flex', gap: '1rem', marginBottom: '2rem' },
  roleBtn: { flex: 1, padding: '1rem', border: '2px solid var(--border)', borderRadius: 'var(--radius)', background: 'transparent', display: 'flex', flexDirection: 'column', alignItems: 'center', color: 'var(--text-light)', transition: 'all 0.2s' },
  roleBtnActive: { borderColor: 'var(--primary)', color: 'var(--primary)', backgroundColor: 'rgba(255, 90, 95, 0.05)' },
  roleBtnActiveNGO: { borderColor: 'var(--secondary)', color: 'var(--secondary)', backgroundColor: 'rgba(0, 166, 153, 0.05)' },
  inputWrapper: { position: 'relative', display: 'flex', alignItems: 'center' },
  icon: { position: 'absolute', left: '0.8rem', color: 'var(--text-light)' },
  footer: { marginTop: '2rem', textAlign: 'center', color: 'var(--text-light)', fontSize: '0.9rem' }
};

export default Register;
