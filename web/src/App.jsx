import React, { useState } from 'react';
import { Download, Search, FileText, Send, Plus, ExternalLink } from 'lucide-react';
import DocModal from './components/DocModal';
import RequestForm from './components/RequestForm';
import docsData from './data/docs.json';
import './App.css';

const App = () => {
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedDoc, setSelectedDoc] = useState(null);
  const [isRequestModalOpen, setIsRequestModalOpen] = useState(false);

  const filteredDocs = docsData.filter(doc => 
    doc.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    doc.description.toLowerCase().includes(searchTerm.toLowerCase())
  );

  return (
    <div className="layout">
      <header className="header glass">
        <div className="header-content container">
          <div className="logo">
            <FileText className="logo-icon" size={28} />
            <span className="logo-text">DocuBundle</span>
          </div>
          
          <div className="search-bar glass">
            <Search size={18} className="search-icon" />
            <input 
              type="text" 
              placeholder="Search documentation..." 
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
            />
          </div>

          <button 
            className="request-btn glass shadow-glow"
            onClick={() => setIsRequestModalOpen(true)}
          >
            <Plus size={18} />
            <span>Request Doc</span>
          </button>
        </div>
      </header>

      <main className="container main-content">
        <section className="hero">
          <h1>Offline Documentation Library</h1>
          <p>Access high-quality PDF exports of your favorite technical docs.</p>
        </section>

        {/* Ad Placeholder Top */}
        <div className="ad-placeholder glass">
          <p>Sponsor</p>
        </div>

        <div className="document-grid">
          {filteredDocs.map(doc => (
            <div 
              key={doc.id} 
              className="doc-card glass"
              onClick={() => setSelectedDoc(doc)}
            >
              <div className="doc-info">
                <h3>{doc.name}</h3>
                <p>{doc.description}</p>
              </div>
              <div className="doc-actions">
                <button 
                  className="download-btn"
                  onClick={(e) => {
                    e.stopPropagation();
                    setSelectedDoc(doc);
                  }}
                >
                  <Download size={18} />
                </button>
              </div>
            </div>
          ))}
          {filteredDocs.length === 0 && (
            <div className="no-results">
              <p>No documentation found for "{searchTerm}"</p>
            </div>
          )}
        </div>

        {/* Ad Placeholder Bottom */}
        <div className="ad-placeholder glass">
          <p>Sponsor</p>
        </div>
      </main>

      <footer className="footer container">
        <p>&copy; 2026 DocuBundle. Powering offline developers.</p>
      </footer>

      {/* Modals */}
      <DocModal 
        doc={selectedDoc} 
        onClose={() => setSelectedDoc(null)} 
      />
      
      <RequestForm 
        isOpen={isRequestModalOpen} 
        onClose={() => setIsRequestModalOpen(false)} 
      />
    </div>
  );
};

export default App;
