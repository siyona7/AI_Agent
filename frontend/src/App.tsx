import React, { useState } from 'react';
import './App.css';
import SearchComponent from './components/SearchComponent';
import ReportComponent from './components/ReportComponent';
import LoadingComponent from './components/LoadingComponent';

interface ReportData {
  summary: string;
  key_insights: string[];
  references: string[];
}

function App() {
  const [currentReport, setCurrentReport] = useState<ReportData | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleResearchStart = () => {
    setCurrentReport(null);
    setError(null);
    setIsLoading(true);
  };

  const handleResearchComplete = (reportData: ReportData) => {
    setCurrentReport(reportData);
    setIsLoading(false);
    setError(null);
  };

  const handleResearchError = (errorMessage: string) => {
    setError(errorMessage);
    setIsLoading(false);
    setCurrentReport(null);
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>Autonomous Web Research Agent</h1>
        <p>Intelligent research assistant that searches the web and generates structured reports</p>
      </header>
      
      <main className="App-main">
        <SearchComponent
          onResearchStart={handleResearchStart}
          onResearchComplete={handleResearchComplete}
          onResearchError={handleResearchError}
          sessionId={sessionId}
          setSessionId={setSessionId}
        />
        
        {isLoading && <LoadingComponent />}
        
        {error && (
          <div className="error-container">
            <h3>Error</h3>
            <p>{error}</p>
          </div>
        )}
        
        {currentReport && !isLoading && (
          <ReportComponent report={currentReport} />
        )}
      </main>
      
      <footer className="App-footer">
        <p>Powered by AI • Real web search • Automated report generation</p>
      </footer>
    </div>
  );
}

export default App;
