import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { LogOut, User, Home, List, Bell, ShieldAlert } from 'lucide-react';

const Navbar = () => {
  const { currentUser, userProfile, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = async () => {
    try {
      await logout();
      navigate('/login');
    } catch (error) {
      console.error('Failed to log out', error);
    }
  };

  return (
    <nav style={styles.navbar}>
      <div style={styles.navContainer}>
        <Link to="/" style={styles.brand}>
          <ShieldAlert color="var(--primary)" size={28} />
          <span style={{ fontWeight: 700, fontSize: '1.25rem' }}>SmartSurplus</span>
        </Link>

        <div style={styles.navLinks}>
          {currentUser && userProfile ? (
            <>
              {userProfile.role === 'restaurant' && (
                <>
                  <Link to="/dashboard" style={styles.link}><Home size={18} /> Dashboard</Link>
                  <Link to="/add-food" style={styles.link}><List size={18} /> Post Surplus</Link>
                </>
              )}
              {userProfile.role === 'ngo' && (
                <>
                  <Link to="/dashboard" style={styles.link}><Home size={18} /> Dashboard</Link>
                  <Link to="/available-food" style={styles.link}><List size={18} /> Available Food</Link>
                </>
              )}
              
              <Link to="/notifications" style={styles.link}><Bell size={18} /> Alerts</Link>
              
              <div style={styles.userMenu}>
                <span style={styles.userName}><User size={18} /> {userProfile.name}</span>
                <button onClick={handleLogout} className="btn btn-outline" style={{ padding: '0.4rem 1rem' }}>
                  <LogOut size={16} /> Logout
                </button>
              </div>
            </>
          ) : (
            <>
              <Link to="/login" className="btn btn-outline" style={{ border: 'none', color: 'var(--text-main)' }}>Login</Link>
              <Link to="/register" className="btn btn-primary">Sign Up</Link>
            </>
          )}
        </div>
      </div>
    </nav>
  );
};

const styles = {
  navbar: {
    backgroundColor: 'var(--surface)',
    borderBottom: '1px solid var(--border)',
    boxShadow: 'var(--shadow-sm)',
    padding: '1rem 2rem',
    position: 'sticky',
    top: 0,
    zIndex: 100
  },
  navContainer: {
    maxWidth: '1200px',
    margin: '0 auto',
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    width: '100%'
  },
  brand: {
    display: 'flex',
    alignItems: 'center',
    gap: '0.5rem',
    color: 'var(--primary)',
    textDecoration: 'none'
  },
  navLinks: {
    display: 'flex',
    alignItems: 'center',
    gap: '1.5rem'
  },
  link: {
    display: 'flex',
    alignItems: 'center',
    gap: '0.4rem',
    color: 'var(--text-main)',
    fontWeight: 500,
    textDecoration: 'none',
    transition: 'color 0.2s'
  },
  userMenu: {
    display: 'flex',
    alignItems: 'center',
    gap: '1rem',
    marginLeft: '1rem',
    paddingLeft: '1rem',
    borderLeft: '1px solid var(--border)'
  },
  userName: {
    display: 'flex',
    alignItems: 'center',
    gap: '0.5rem',
    fontWeight: 500,
    color: 'var(--secondary)'
  }
};

export default Navbar;
