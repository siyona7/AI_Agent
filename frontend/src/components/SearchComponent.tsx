import React, { useState } from 'react';
import './SearchComponent.css';

interface SearchComponentProps {
  onResearchStart: () => void;
  onResearchComplete: (reportData: any) => void;
  onResearchError: (error: string) => void;
  sessionId: string | null;
  setSessionId: (sessionId: string) => void;
}

const SearchComponent: React.FC<SearchComponentProps> = ({
  onResearchStart,
  onResearchComplete,
  onResearchError,
  sessionId,
  setSessionId
}) => {
  const [query, setQuery] = useState('');
  const [numSources, setNumSources] = useState(5);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!query.trim()) {
      onResearchError('Please enter a research question');
      return;
    }

    if (query.trim().length < 3) {
      onResearchError('Query must be at least 3 characters long');
      return;
    }

    setIsSubmitting(true);
    onResearchStart();

    try {
      // Start research session
      const response = await fetch(`${API_BASE_URL}/research`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          query: query.trim(),
          num_sources: numSources
        })
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to start research');
      }

      const researchData = await response.json();
      setSessionId(researchData.session_id);

      // Poll for results
      await pollForResults(researchData.session_id);

    } catch (error) {
      console.error('Research error:', error);
      onResearchError(error instanceof Error ? error.message : 'An unexpected error occurred');
      setIsSubmitting(false);
    }
  };

  const pollForResults = async (sessionId: string) => {
    const maxAttempts = 60; // 5 minutes with 5-second intervals
    let attempts = 0;

    const poll = async () => {
      try {
        const response = await fetch(`${API_BASE_URL}/research/${sessionId}/report`);
        
        if (response.status === 202) {
          // Still processing
          attempts++;
          if (attempts < maxAttempts) {
            setTimeout(poll, 5000); // Poll every 5 seconds
          } else {
            onResearchError('Research is taking longer than expected. Please try again.');
            setIsSubmitting(false);
          }
        } else if (response.ok) {
          // Research completed
          const reportData = await response.json();
          onResearchComplete(reportData);
          setIsSubmitting(false);
        } else {
          // Error occurred
          const errorData = await response.json();
          throw new Error(errorData.detail || 'Failed to get research results');
        }
      } catch (error) {
        console.error('Polling error:', error);
        onResearchError(error instanceof Error ? error.message : 'Failed to get research results');
        setIsSubmitting(false);
      }
    };

    poll();
  };

  return (
    <div className="search-component">
      <div className="search-header">
        <h2>Start Your Research</h2>
        <p>Enter a question and let AI search the web to generate a comprehensive report</p>
      </div>
      
      <form onSubmit={handleSubmit} className="search-form">
        <div className="query-input-group">
          <label htmlFor="query" className="query-label">
            Research Question
          </label>
          <textarea
            id="query"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="e.g., What are the latest developments in renewable energy?"
            className="query-textarea"
            rows={3}
            disabled={isSubmitting}
          />
        </div>

        <div className="options-group">
          <label htmlFor="numSources" className="options-label">
            Number of Sources: {numSources}
          </label>
          <input
            id="numSources"
            type="range"
            min="1"
            max="10"
            value={numSources}
            onChange={(e) => setNumSources(parseInt(e.target.value))}
            className="sources-slider"
            disabled={isSubmitting}
          />
          <div className="slider-labels">
            <span>1</span>
            <span>5</span>
            <span>10</span>
          </div>
        </div>

        <button
          type="submit"
          className="generate-button"
          disabled={isSubmitting || !query.trim()}
        >
          {isSubmitting ? 'Starting Research...' : 'Generate Report'}
        </button>
      </form>

      {sessionId && (
        <div className="session-info">
          <p>Session ID: {sessionId}</p>
        </div>
      )}
    </div>
  );
};

export default SearchComponent;
