import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import '../styles/HomePage.css';
import ecoDeliveryIllustration from '../assets/eco-delivery-illustration.svg';
import problemIllustration from '../assets/problem-illustration.svg';
import solutionIllustration from '../assets/solution-illustration.svg';

const HomePage = () => {
  const navigate = useNavigate();

  const handleSignUp = () => {
    navigate('/auth');
  };

  return (
    <main>
      {/* Hero Section */}
      <section className="hero">
        <div className="container">
          <div className="hero-content">
            <h1 className="hero-title">Eco-Friendly Food Delivery That Makes a Difference</h1>
            <p className="hero-subtitle">
              Optimizing routes, reducing emissions, and making food delivery more sustainable.
            </p>
            <div className="hero-buttons">
              <Link to="/how-it-works" className="btn">Learn How It Works</Link>
              <button onClick={handleSignUp} className="btn btn-outline">Sign Up Now</button>
            </div>
          </div>
          <div className="hero-image">
            <img src={ecoDeliveryIllustration} alt="Eco-friendly food delivery illustration" />
          </div>
        </div>
      </section>

      {/* Problem Statement Section */}
      <section className="section problem-statement">
        <div className="container">
          <div className="section-header">
            <h2 className="section-title">The Problem We're Solving</h2>
            <div className="section-divider"></div>
          </div>
          <div className="problem-content">
            <div className="problem-image">
              <img src={problemIllustration} alt="Traditional food delivery problems" />
            </div>
            <div className="problem-text">
              <h3>Traditional Food Delivery Challenges</h3>
              <p>
                Traditional food delivery services like Zomato face significant inefficiencies in their operations:
              </p>
              <ul className="problem-list">
                <li>
                  <i className="fas fa-route problem-icon"></i>
                  <span>Redundant travel routes with each rider independently picking up and delivering food</span>
                </li>
                <li>
                  <i className="fas fa-gas-pump problem-icon"></i>
                  <span>High fuel consumption leading to increased carbon emissions</span>
                </li>
                <li>
                  <i className="fas fa-balance-scale problem-icon"></i>
                  <span>Uneven workload distribution among delivery personnel</span>
                </li>
                <li>
                  <i className="fas fa-clock problem-icon"></i>
                  <span>Longer delivery times and higher operational costs</span>
                </li>
                <li>
                  <i className="fas fa-car problem-icon"></i>
                  <span>Excessive vehicle movement contributing to traffic congestion</span>
                </li>
              </ul>
              <p className="problem-conclusion">
                These issues not only impact business efficiency but also contribute to environmental degradation,
                making traditional food delivery systems less sustainable in the long run.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Our Goal Section */}
      <section className="section our-goal">
        <div className="container">
          <div className="section-header">
            <h2 className="section-title">Our Mission</h2>
            <div className="section-divider"></div>
          </div>
          <div className="goal-content">
            <div className="goal-text">
              <h3>Reimagining Food Delivery for a Greener Tomorrow</h3>
              <p>
                At EcoEats, we're committed to revolutionizing food delivery through innovative route optimization
                and collaborative delivery models that benefit everyone:
              </p>
              <ul className="goal-list">
                <li>
                  <i className="fas fa-map-marked-alt goal-icon"></i>
                  <span>Implement intelligent route optimization algorithms to minimize travel distance</span>
                </li>
                <li>
                  <i className="fas fa-leaf goal-icon"></i>
                  <span>Reduce carbon footprint by up to 40% compared to traditional delivery methods</span>
                </li>
                <li>
                  <i className="fas fa-users goal-icon"></i>
                  <span>Create a collaborative delivery network that optimizes resources and workload</span>
                </li>
                <li>
                  <i className="fas fa-clock goal-icon"></i>
                  <span>Decrease average delivery time while maintaining food quality</span>
                </li>
                <li>
                  <i className="fas fa-hand-holding-usd goal-icon"></i>
                  <span>Lower operational costs for restaurants and delivery services</span>
                </li>
              </ul>
              <p className="goal-conclusion">
                By addressing these challenges, we're creating a more sustainable, efficient, and environmentally 
                friendly food delivery ecosystem that serves communities without harming our planet.
              </p>
            </div>
            <div className="goal-image">
              <img src={solutionIllustration} alt="Eco-friendly delivery solution" />
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="section features">
        <div className="container">
          <div className="section-header">
            <h2 className="section-title">Our Innovative Approach</h2>
            <div className="section-divider"></div>
            <p className="section-subtitle">How we're transforming food delivery with technology and sustainability</p>
          </div>
          <div className="features-grid">
            <div className="feature-card">
              <div className="feature-icon">
                <i className="fas fa-route"></i>
              </div>
              <h3 className="feature-title">Smart Route Optimization</h3>
              <p className="feature-description">
                Our algorithms calculate the most efficient delivery routes, minimizing distance and time.
              </p>
            </div>
            <div className="feature-card">
              <div className="feature-icon">
                <i className="fas fa-network-wired"></i>
              </div>
              <h3 className="feature-title">Collaborative Delivery Network</h3>
              <p className="feature-description">
                Drivers work together in a coordinated system to maximize efficiency and minimize redundancy.
              </p>
            </div>
            <div className="feature-card">
              <div className="feature-icon">
                <i className="fas fa-leaf"></i>
              </div>
              <h3 className="feature-title">Carbon Footprint Reduction</h3>
              <p className="feature-description">
                Our approach significantly reduces emissions compared to traditional delivery services.
              </p>
            </div>
            <div className="feature-card">
              <div className="feature-icon">
                <i className="fas fa-chart-line"></i>
              </div>
              <h3 className="feature-title">Real-time Analytics</h3>
              <p className="feature-description">
                Data-driven insights help continuously improve route efficiency and service quality.
              </p>
            </div>
            <div className="feature-card">
              <div className="feature-icon">
                <i className="fas fa-bicycle"></i>
              </div>
              <h3 className="feature-title">Green Transportation Options</h3>
              <p className="feature-description">
                We prioritize electric vehicles and bicycles for shorter routes to further reduce emissions.
              </p>
            </div>
            <div className="feature-card">
              <div className="feature-icon">
                <i className="fas fa-hand-holding-heart"></i>
              </div>
              <h3 className="feature-title">Community Impact</h3>
              <p className="feature-description">
                Creating more sustainable cities while providing excellent service to customers and restaurants.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Call to Action Section */}
      <section className="cta-section">
        <div className="container">
          <div className="cta-content">
            <h2 className="cta-title">Ready to Join the Green Delivery Revolution?</h2>
            <p className="cta-text">
              Whether you're a restaurant, a delivery driver, or a hungry customer,
              be part of the solution for a more sustainable food delivery ecosystem.
            </p>
            <div className="cta-buttons">
              <button onClick={handleSignUp} className="btn">Get Started</button>
              <Link to="/contact" className="btn btn-outline">Contact Us</Link>
            </div>
          </div>
        </div>
      </section>
    </main>
  );
};

export default HomePage; 