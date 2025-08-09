import React, { useState, useEffect, lazy, Suspense } from 'react';
import { useNavigate } from 'react-router-dom';
import '../styles/Dashboard.css';

// Lazy load the AgentLocations component
const AgentLocations = lazy(() => import('./AgentLocations'));

const Dashboard = () => {
    const [deliveryData, setDeliveryData] = useState([]);
    const [stats, setStats] = useState({
        totalDeliveries: 0,
        completedDeliveries: 0,
        pendingDeliveries: 0
    });
    const [showLocations, setShowLocations] = useState(false);
    const [isMounted, setIsMounted] = useState(false);
    const navigate = useNavigate();

    // Get agentId from localStorage
    const agentId = localStorage.getItem('agentId');

    useEffect(() => {
        setIsMounted(true);
        // Check if user is logged in
        const authToken = localStorage.getItem('authToken');
        if (!authToken) {
            navigate('/auth');
            return;
        }

        // Mock API call to fetch delivery data
        const fetchDeliveryData = async () => {
            try {
                // In a real app, this would be an API call
                const mockData = [
                    {
                        id: 1,
                        customerName: 'John Doe',
                        address: '123 Main St',
                        status: 'completed',
                        date: '2024-03-15'
                    },
                    {
                        id: 2,
                        customerName: 'Jane Smith',
                        address: '456 Oak Ave',
                        status: 'pending',
                        date: '2024-03-16'
                    }
                ];

                setDeliveryData(mockData);
                setStats({
                    totalDeliveries: mockData.length,
                    completedDeliveries: mockData.filter(d => d.status === 'completed').length,
                    pendingDeliveries: mockData.filter(d => d.status === 'pending').length
                });
            } catch (error) {
                console.error('Error fetching delivery data:', error);
            }
        };

        fetchDeliveryData();
    }, [navigate]);

    if (!isMounted) {
        return null;
    }

    return (
        <div className="dashboard">
            <div className="dashboard-header">
                <h1>Delivery Agent Dashboard</h1>
                <button 
                    className="view-locations-btn"
                    onClick={() => setShowLocations(!showLocations)}
                >
                    {showLocations ? 'Hide Assigned Locations' : 'View Assigned Locations'}
                </button>
            </div>

            <div className="stats-container">
                <div className="stat-card">
                    <h3>Total Deliveries</h3>
                    <p>{stats.totalDeliveries}</p>
                </div>
                <div className="stat-card">
                    <h3>Completed</h3>
                    <p>{stats.completedDeliveries}</p>
                </div>
                <div className="stat-card">
                    <h3>Pending</h3>
                    <p>{stats.pendingDeliveries}</p>
                </div>
            </div>

            {showLocations && (
                <div className="locations-section">
                    <h2>Assigned Delivery Locations</h2>
                    <Suspense fallback={<div>Loading map...</div>}>
                        <AgentLocations agentId={agentId} />
                    </Suspense>
                </div>
            )}

            <div className="delivery-list">
                <h2>Recent Deliveries</h2>
                {deliveryData.map(delivery => (
                    <div key={delivery.id} className="delivery-card">
                        <h3>{delivery.customerName}</h3>
                        <p><strong>Address:</strong> {delivery.address}</p>
                        <p><strong>Status:</strong> {delivery.status}</p>
                        <p><strong>Date:</strong> {delivery.date}</p>
                    </div>
                ))}
            </div>
        </div>
    );
};

export default Dashboard; 