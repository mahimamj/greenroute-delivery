import React, { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import '../styles/Navbar.css';

const Navbar = () => {
  const [menuOpen, setMenuOpen] = useState(false);
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [userName, setUserName] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    // Check if the user is authenticated
    const authToken = localStorage.getItem('authToken');
    const storedName = localStorage.getItem('userName');
    
    if (authToken) {
      setIsAuthenticated(true);
      setUserName(storedName || 'User');
    }
  }, []);

  const toggleMenu = () => {
    setMenuOpen(!menuOpen);
  };

  const handleLogout = () => {
    localStorage.removeItem('authToken');
    localStorage.removeItem('userName');
    localStorage.removeItem('userRole');
    setIsAuthenticated(false);
    navigate('/');
  };

  const handleDashboard = () => {
    navigate('/dashboard');
  };

  const handleLogin = () => {
    navigate('/auth');
  };

  return (
    <nav className="navbar">
      <div className="container navbar-container">
        <Link to="/" className="logo">
          <span className="logo-text">Eco<span className="logo-highlight">Eats</span></span>
        </Link>
        
        <div className="mobile-toggle" onClick={toggleMenu}>
          <i className={menuOpen ? "fas fa-times" : "fas fa-bars"}></i>
        </div>
        
        <ul className={`nav-menu ${menuOpen ? 'active' : ''}`}>
          <li><Link to="/" className="nav-link">Home</Link></li>
          <li><Link to="/about" className="nav-link">About</Link></li>
          <li><Link to="/how-it-works" className="nav-link">How It Works</Link></li>
          <li><Link to="/contact" className="nav-link">Contact</Link></li>
        </ul>
        
        <div className={`nav-buttons ${menuOpen ? 'active' : ''}`}>
          {isAuthenticated ? (
            <>
              <span className="user-greeting">Hi, {userName}</span>
              <button onClick={handleDashboard} className="btn-outline nav-btn">Dashboard</button>
              <button onClick={handleLogout} className="btn nav-btn">Logout</button>
            </>
          ) : (
            <>
              <button onClick={handleLogin} className="btn-outline nav-btn">Login</button>
              <button onClick={handleLogin} className="btn nav-btn">Sign Up</button>
            </>
          )}
        </div>
      </div>
    </nav>
  );
};

export default Navbar; 