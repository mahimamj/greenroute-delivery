import React, { useState, useEffect } from 'react';
import { MapContainer, TileLayer, Marker, Popup, Polyline } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import '../styles/AgentLocations.css';
import { API_ENDPOINTS, fetchOptions } from '../config/api';

// Fix for default marker icons
delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
    iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon-2x.png',
    iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png',
    shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
});

const AgentLocations = ({ agentId }) => {
    const [locations, setLocations] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [mapCenter, setMapCenter] = useState([20.5937, 78.9629]); // Default center of India

    useEffect(() => {
        const fetchLocations = async () => {
            try {
                setLoading(true);
                setError(null);
                
                const response = await fetch(API_ENDPOINTS.AGENT_LOCATIONS(agentId), {
                    method: 'GET',
                    headers: {
                        'Content-Type': 'application/json',
                        'Accept': 'application/json'
                    },
                    credentials: 'include'
                });

                if (!response.ok) {
                    throw new Error(`HTTP error! status: ${response.status}`);
                }
                
                const data = await response.json();
                
                // Validate coordinates before setting
                const validLocations = data.filter(loc => 
                    typeof loc.latitude === 'number' && 
                    typeof loc.longitude === 'number' &&
                    !isNaN(loc.latitude) && 
                    !isNaN(loc.longitude)
                );
                
                setLocations(validLocations);
                
                // Set map center to first valid location if available
                if (validLocations.length > 0) {
                    setMapCenter([validLocations[0].latitude, validLocations[0].longitude]);
                }
            } catch (err) {
                console.error('Error fetching locations:', err);
                setError(err.message || 'Failed to fetch locations. Please try again later.');
            } finally {
                setLoading(false);
            }
        };

        if (agentId) {
            fetchLocations();
        }
    }, [agentId]);

    if (loading) {
        return <div className="loading">Loading locations...</div>;
    }

    if (error) {
        return <div className="error">Error: {error}</div>;
    }

    if (!locations.length) {
        return <div className="no-locations">No locations assigned yet.</div>;
    }

    return (
        <div className="locations-map-container">
            <MapContainer 
                center={mapCenter} 
                zoom={13} 
                style={{ height: '500px', width: '100%' }}
            >
                <TileLayer
                    url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                    attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
                />
                {locations.map((location, index) => (
                    <Marker 
                        key={`marker-${index}`}
                        position={[location.latitude, location.longitude]}
                    >
                        <Popup>
                            <div className="popup-content">
                                <h3>{location.customer_name || 'Delivery Location'}</h3>
                                <p><strong>Address:</strong> {location.address}</p>
                                <p><strong>Phone:</strong> {location.phone || 'N/A'}</p>
                            </div>
                        </Popup>
                    </Marker>
                ))}
                {/* Draw path between locations */}
                {locations.length > 1 && (
                    <Polyline
                        positions={locations.map(loc => [loc.latitude, loc.longitude])}
                        pathOptions={{ color: '#009688', weight: 5, opacity: 0.7 }}
                    />
                )}
            </MapContainer>
        </div>
    );
};

export default AgentLocations; 