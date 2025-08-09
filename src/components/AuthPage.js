import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import '../styles/AuthPage.css';
import { API_ENDPOINTS, fetchOptions } from '../config/api';

const AuthPage = () => {
  const [isLogin, setIsLogin] = useState(true);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [name, setName] = useState('');
  const [phone, setPhone] = useState('');
  const [isDeliveryAgent, setIsDeliveryAgent] = useState(true);
  const [isAvailable, setIsAvailable] = useState(false);
  const [vehicleType, setVehicleType] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  
  const navigate = useNavigate();

  const toggleAuthMode = () => {
    setIsLogin(!isLogin);
    setError('');
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    if (!email || !password) {
      setError('Email and password are required');
      setLoading(false);
      return;
    }

    try {
      if (isLogin) {
        if (isDeliveryAgent) {
          // Login API call for delivery agent
          const response = await fetch(API_ENDPOINTS.LOGIN, {
            method: 'POST',
            ...fetchOptions,
            body: JSON.stringify({
              email,
              password,
              is_available: isAvailable ? 1 : 0,
              vehicle_type: vehicleType
            }),
            credentials: 'include',
            mode: 'cors'
          });

          if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.error || `Authentication failed (Status: ${response.status})`);
          }

          const data = await response.json();
          
          if (!data.success) {
            throw new Error(data.error || 'Authentication failed');
          }
          
          // Store auth data
          localStorage.setItem('authToken', data.token || 'sample-auth-token');
          localStorage.setItem('userRole', 'delivery_agent');
          localStorage.setItem('userName', data.agent?.name || email.split('@')[0]);
          localStorage.setItem('agentId', data.agent?.id || '1');
          navigate('/dashboard');
        } else {
          // Customer login - For demo, we'll simulate an API call
          // In a real app, you would have a proper API endpoint for customer login
          try {
            // Simulated API response for demo purposes
            // In production, replace this with an actual API call
            const mockResponse = await new Promise((resolve) => {
              setTimeout(() => {
                if (email.includes('@') && password.length >= 6) {
                  resolve({
                    ok: true,
                    json: () => Promise.resolve({
                      token: 'sample-customer-token',
                      user: { name: email.split('@')[0], id: 'cust-1' }
                    })
                  });
                } else {
                  resolve({
                    ok: false,
                    json: () => Promise.resolve({ error: 'Invalid email or password' })
                  });
                }
              }, 800);
            });

            if (!mockResponse.ok) {
              const errorData = await mockResponse.json();
              throw new Error(errorData.error || 'Authentication failed');
            }

            const data = await mockResponse.json();
            localStorage.setItem('authToken', data.token);
            localStorage.setItem('userRole', 'customer');
            localStorage.setItem('userName', data.user.name);
            localStorage.setItem('customerId', data.user.id);
            navigate('/dashboard');
          } catch (error) {
            throw new Error(error.message || 'Authentication failed');
          }
        }
      } else {
        // Registration logic
        // Validate required fields for registration
        if (!name || !email || !password || !phone) {
          setError('Name, email, password and phone are required');
          setLoading(false);
          return;
        }

        if (isDeliveryAgent && isAvailable && !vehicleType) {
          setError('Please select a vehicle type');
          setLoading(false);
          return;
        }

        if (isDeliveryAgent) {
          // Register API call for delivery agent
                  const response = await fetch(API_ENDPOINTS.REGISTER, {
          method: 'POST',
          ...fetchOptions,
            body: JSON.stringify({
              name,
              email,
              password,
              phone,
              is_available: isAvailable ? 1 : 0,
              vehicle_type: vehicleType
            }),
            credentials: 'include',
            mode: 'cors'
          });

          if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.error || `Registration failed (Status: ${response.status})`);
          }

          const data = await response.json();
          
          if (!data.success) {
            throw new Error(data.error || 'Registration failed');
          }
          
          localStorage.setItem('authToken', data.token || 'sample-auth-token');
          localStorage.setItem('userRole', 'delivery_agent');
          localStorage.setItem('userName', name);
          localStorage.setItem('agentId', data.agent?.id || '1');
          navigate('/dashboard');
        } else {
          // Customer registration - For demo, we'll simulate an API call
          try {
            // Simulated API response
            const mockResponse = await new Promise((resolve) => {
              setTimeout(() => {
                if (email.includes('@') && password.length >= 6) {
                  resolve({
                    ok: true,
                    json: () => Promise.resolve({
                      token: 'sample-customer-token',
                      user: { name: name, id: 'cust-1' }
                    })
                  });
                } else {
                  resolve({
                    ok: false,
                    json: () => Promise.resolve({ 
                      error: email.includes('@') ? 'Password must be at least 6 characters' : 'Invalid email format' 
                    })
                  });
                }
              }, 800);
            });

            if (!mockResponse.ok) {
              const errorData = await mockResponse.json();
              throw new Error(errorData.error || 'Registration failed');
            }

            const data = await mockResponse.json();
            localStorage.setItem('authToken', data.token);
            localStorage.setItem('userRole', 'customer');
            localStorage.setItem('userName', name);
            localStorage.setItem('customerId', data.user.id);
            navigate('/dashboard');
          } catch (error) {
            throw new Error(error.message || 'Registration failed');
          }
        }
      }
    } catch (err) {
      console.error('Authentication error:', err);
      setError(err.message || 'Authentication failed. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleVehicleTypeChange = (type) => {
    setVehicleType(type);
  };

  return (
    <div className="auth-container">
      <div className="auth-card">
        <div className="auth-header">
          <h2>{isLogin ? 'Sign In' : 'Create Account'}</h2>
          <p>Welcome to the EcoEats delivery network</p>
        </div>

        <div className="role-toggle">
          <button 
            className={isDeliveryAgent ? 'active' : ''} 
            onClick={() => setIsDeliveryAgent(true)}
          >
            Delivery Agent
          </button>
          <button 
            className={!isDeliveryAgent ? 'active' : ''} 
            onClick={() => setIsDeliveryAgent(false)}
          >
            Customer
          </button>
        </div>

        {error && <div className="auth-error">{error}</div>}

        <form onSubmit={handleSubmit} className="auth-form">
          {!isLogin && (
            <>
              <div className="form-group">
                <label htmlFor="name">Full Name</label>
                <input
                  type="text"
                  id="name"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder="Enter your full name"
                  required
                />
              </div>
              <div className="form-group">
                <label htmlFor="phone">Phone Number</label>
                <input
                  type="tel"
                  id="phone"
                  value={phone}
                  onChange={(e) => setPhone(e.target.value)}
                  placeholder="Enter your phone number"
                  required
                />
              </div>
            </>
          )}
          
          <div className="form-group">
            <label htmlFor="email">Email Address</label>
            <input
              type="email"
              id="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="Enter your email"
              required
            />
          </div>
          
          <div className="form-group">
            <label htmlFor="password">Password</label>
            <input
              type="password"
              id="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Enter your password"
              required
            />
          </div>

          {isDeliveryAgent && (
            <div className="delivery-options">
              <div className="form-group vehicle-availability">
                <label>Vehicle Available?</label>
                <div className="radio-group">
                  <label className="radio-label">
                    <input
                      type="radio"
                      name="isAvailable"
                      checked={isAvailable}
                      onChange={() => setIsAvailable(true)}
                    />
                    <span className="radio-circle"></span>
                    <span>Yes</span>
                  </label>
                  <label className="radio-label">
                    <input
                      type="radio"
                      name="isAvailable"
                      checked={!isAvailable}
                      onChange={() => {
                        setIsAvailable(false);
                        setVehicleType('');
                      }}
                    />
                    <span className="radio-circle"></span>
                    <span>No</span>
                  </label>
                </div>
              </div>

              {isAvailable && (
                <div className="form-group vehicle-type">
                  <label>Select Vehicle Type</label>
                  <div className="checkbox-group">
                    {['Bike', 'Scooter', 'EV'].map((type) => (
                      <label key={type} className="checkbox-label">
                        <input
                          type="radio"
                          name="vehicleType"
                          checked={vehicleType === type}
                          onChange={() => handleVehicleTypeChange(type)}
                        />
                        <span className="checkbox-circle"></span>
                        <span>{type}</span>
                      </label>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          {isDeliveryAgent && (
            <div className="delivery-info">
              <p>As a delivery agent, you'll help make EcoEats more sustainable and eco-friendly.</p>
            </div>
          )}

          <button type="submit" className="auth-button" disabled={loading}>
            {loading ? 'Processing...' : isLogin ? 'Sign In' : 'Sign Up'}
          </button>
        </form>

        <div className="auth-footer">
          <p>
            {isLogin ? "Don't have an account? " : "Already have an account? "}
            <button className="toggle-auth" onClick={toggleAuthMode}>
              {isLogin ? 'Sign Up' : 'Sign In'}
            </button>
          </p>
        </div>
      </div>
    </div>
  );
};

export default AuthPage;