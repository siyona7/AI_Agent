import React, { useState, useEffect } from 'react';
import './LoadingComponent.css';

interface LoadingComponentProps {}

const LoadingComponent: React.FC<LoadingComponentProps> = () => {
  const [currentStep, setCurrentStep] = useState(0);
  const [dots, setDots] = useState('.');

  const steps = [
    'Processing and refining query...',
    'Searching the web for relevant sources...',
    'Extracting content from web pages...',
    'Summarizing content with AI...',
    'Synthesizing information from all sources...',
    'Generating final research report...'
  ];

  useEffect(() => {
    const stepInterval = setInterval(() => {
      setCurrentStep((prev) => (prev + 1) % steps.length);
    }, 8000); // Change step every 8 seconds

    return () => clearInterval(stepInterval);
  }, []);

  useEffect(() => {
    const dotsInterval = setInterval(() => {
      setDots((prev) => {
        if (prev === '...') return '.';
        return prev + '.';
      });
    }, 500);

    return () => clearInterval(dotsInterval);
  }, []);

  return (
    <div className="loading-component">
      <div className="loading-container">
        <div className="loading-animation">
          <div className="loading-spinner"></div>
          <div className="loading-orb orb-1"></div>
          <div className="loading-orb orb-2"></div>
          <div className="loading-orb orb-3"></div>
        </div>
        
        <div className="loading-content">
          <h2 className="loading-title">Research in Progress</h2>
          <p className="loading-step">
            {steps[currentStep]}{dots}
          </p>
          
          <div className="loading-progress">
            <div className="progress-bar">
              <div 
                className="progress-fill"
                style={{ 
                  width: `${((currentStep + 1) / steps.length) * 100}%`,
                  transition: 'width 0.5s ease-in-out'
                }}
              ></div>
            </div>
            <div className="progress-text">
              Step {currentStep + 1} of {steps.length}
            </div>
          </div>
          
          <div className="loading-steps">
            {steps.map((step, index) => (
              <div 
                key={index} 
                className={`step-indicator ${index <= currentStep ? 'active' : 'inactive'}`}
              >
                <div className="step-dot"></div>
                <span className="step-text">{step}</span>
              </div>
            ))}
          </div>
        </div>
        
        <div className="loading-message">
          <p>Our AI is searching multiple sources and synthesizing information to create your comprehensive research report.</p>
          <p className="loading-note">This usually takes 30-60 seconds depending on the complexity of your query.</p>
        </div>
      </div>
    </div>
  );
};

export default LoadingComponent;
