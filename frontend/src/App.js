import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { Toaster } from './components/ui/sonner';
import TopBar from './components/TopBar';
import Dashboard from './pages/Dashboard';
import ChartPage from './pages/ChartPage';
import HistoryPage from './pages/HistoryPage';
import './App.css';

function App() {
  return (
    <Router>
      <div className="min-h-screen bg-background bg-noise">
        <TopBar />
        <main className="relative z-10">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/chart/:symbol" element={<ChartPage />} />
            <Route path="/chart" element={<ChartPage />} />
            <Route path="/history" element={<HistoryPage />} />
          </Routes>
        </main>
        <Toaster position="top-right" theme="dark" richColors />
      </div>
    </Router>
  );
}

export default App;
