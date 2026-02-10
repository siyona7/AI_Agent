import React, { useState } from 'react';
import './ReportComponent.css';

interface ReportComponentProps {
  report: {
    summary: string;
    key_insights: string[];
    references: string[];
  };
}

const ReportComponent: React.FC<ReportComponentProps> = ({ report }) => {
  const [copySuccess, setCopySuccess] = useState(false);

  const formatReferences = (references: string[]) => {
    return references.map((ref, index) => {
      // Extract title from URL if possible
      let displayText = ref;
      try {
        const url = new URL(ref);
        // Use domain as fallback if no clear title
        displayText = url.hostname.replace('www.', '');
      } catch (e) {
        // Keep original if URL parsing fails
      }
      
      return (
        <div key={index} className="reference-item">
          <a 
            href={ref} 
            target="_blank" 
            rel="noopener noreferrer"
            className="reference-link"
          >
            {displayText}
          </a>
        </div>
      );
    });
  };

  const generateReportText = () => {
    let reportText = 'AUTONOMOUS WEB RESEARCH AGENT - RESEARCH REPORT\n\n';
    reportText += 'SUMMARY OF FINDINGS\n';
    reportText += '==================\n\n';
    reportText += report.summary + '\n\n';
    
    reportText += 'KEY INSIGHTS\n';
    reportText += '============\n\n';
    report.key_insights.forEach((insight, index) => {
      reportText += `${index + 1}. ${insight}\n`;
    });
    reportText += '\n';
    
    reportText += 'REFERENCES\n';
    reportText += '==========\n\n';
    report.references.forEach((ref, index) => {
      reportText += `${index + 1}. ${ref}\n`;
    });
    
    return reportText;
  };

  const copyToClipboard = async () => {
    try {
      const reportText = generateReportText();
      await navigator.clipboard.writeText(reportText);
      setCopySuccess(true);
      setTimeout(() => setCopySuccess(false), 2000);
    } catch (err) {
      console.error('Failed to copy text: ', err);
      // Fallback for older browsers
      const textArea = document.createElement('textarea');
      textArea.value = generateReportText();
      document.body.appendChild(textArea);
      textArea.select();
      document.execCommand('copy');
      document.body.removeChild(textArea);
      setCopySuccess(true);
      setTimeout(() => setCopySuccess(false), 2000);
    }
  };

  const downloadPDF = () => {
    // Create a new window with print-friendly content
    const printWindow = window.open('', '_blank');
    if (!printWindow) {
      alert('Please allow popups to download PDF');
      return;
    }

    const reportContent = `
      <!DOCTYPE html>
      <html>
      <head>
        <title>Research Report</title>
        <style>
          body {
            font-family: Arial, sans-serif;
            line-height: 1.6;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
            color: #333;
          }
          h1 {
            color: #2c3e50;
            border-bottom: 2px solid #3498db;
            padding-bottom: 10px;
          }
          h2 {
            color: #2c3e50;
            margin-top: 30px;
            border-left: 4px solid #3498db;
            padding-left: 15px;
          }
          .summary {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            margin: 20px 0;
          }
          .insights {
            margin: 20px 0;
          }
          .insight-item {
            margin: 10px 0;
            padding-left: 20px;
            position: relative;
          }
          .insight-item:before {
            content: "•";
            position: absolute;
            left: 0;
            color: #3498db;
            font-weight: bold;
          }
          .references {
            margin: 20px 0;
          }
          .reference-item {
            margin: 10px 0;
            padding: 10px;
            background: #f8f9fa;
            border-radius: 5px;
            border-left: 3px solid #27ae60;
          }
          .reference-link {
            color: #2980b9;
            text-decoration: none;
          }
          .footer {
            margin-top: 40px;
            padding-top: 20px;
            border-top: 1px solid #eee;
            text-align: center;
            color: #7f8c8d;
            font-size: 0.9em;
          }
          @media print {
            body { margin: 0; }
            .no-print { display: none; }
          }
        </style>
      </head>
      <body>
        <h1>AUTONOMOUS WEB RESEARCH AGENT</h1>
        <h2>Research Report</h2>
        
        <div class="summary">
          <h2>Summary of Findings</h2>
          <p>${report.summary.replace(/\n/g, '<br>')}</p>
        </div>
        
        <div class="insights">
          <h2>Key Insights</h2>
          ${report.key_insights.map(insight => `<div class="insight-item">${insight}</div>`).join('')}
        </div>
        
        <div class="references">
          <h2>References</h2>
          ${report.references.map((ref, index) => `
            <div class="reference-item">
              <a href="${ref}" target="_blank" class="reference-link">${index + 1}. ${ref}</a>
            </div>
          `).join('')}
        </div>
        
        <div class="footer">
          <p>This report was generated automatically by the Autonomous Web Research Agent.</p>
          <p>Generated on ${new Date().toLocaleString()}</p>
        </div>
      </body>
      </html>
    `;

    printWindow.document.write(reportContent);
    printWindow.document.close();
    
    // Wait for content to load, then trigger print
    printWindow.onload = () => {
      setTimeout(() => {
        printWindow.print();
        printWindow.close();
      }, 500);
    };
  };

  return (
    <div className="report-component">
      <div className="report-header">
        <div className="header-content">
          <h2>Research Report</h2>
          <div className="report-badge">AI Generated</div>
        </div>
        <div className="action-buttons">
          <button 
            onClick={copyToClipboard} 
            className={`action-button copy-button ${copySuccess ? 'success' : ''}`}
            title="Copy report text to clipboard"
          >
            {copySuccess ? '✓ Copied!' : '📋 Copy Text'}
          </button>
          <button 
            onClick={downloadPDF} 
            className="action-button pdf-button"
            title="Download report as PDF"
          >
            📄 Download PDF
          </button>
        </div>
      </div>

      <section className="report-section">
        <h3>Summary of Findings</h3>
        <div className="summary-content">
          {report.summary.split('\n').map((paragraph, index) => (
            <p key={index} className="summary-paragraph">
              {paragraph}
            </p>
          ))}
        </div>
      </section>

      <section className="report-section">
        <h3>Key Insights</h3>
        <div className="insights-list">
          {report.key_insights.map((insight, index) => (
            <div key={index} className="insight-item">
              <div className="insight-bullet">•</div>
              <div className="insight-text">{insight}</div>
            </div>
          ))}
        </div>
      </section>

      <section className="report-section">
        <h3>References</h3>
        <div className="references-list">
          {formatReferences(report.references)}
        </div>
      </section>

      <div className="report-footer">
        <p className="report-disclaimer">
          This report was generated automatically by the Autonomous Web Research Agent.
          Please verify critical information from the provided sources.
        </p>
      </div>
    </div>
  );
};

export default ReportComponent;
