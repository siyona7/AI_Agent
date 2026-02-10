import React from 'react';
import { render, screen } from '@testing-library/react';
import App from './App';

test('renders autonomous web research agent', () => {
  render(<App />);
  const titleElement = screen.getByText(/Autonomous Web Research Agent/i);
  expect(titleElement).toBeInTheDocument();
  
  const subtitleElement = screen.getByText(/Intelligent research assistant/i);
  expect(subtitleElement).toBeInTheDocument();
  
  const searchButton = screen.getByText(/Generate Report/i);
  expect(searchButton).toBeInTheDocument();
});
