import React, { useState } from 'react';
import { X, Send, Link as LinkIcon } from 'lucide-react';

const RequestForm = ({ isOpen, onClose }) => {
  const [url, setUrl] = useState('');
  const [submitted, setSubmitted] = useState(false);

  if (!isOpen) return null;

  const handleSubmit = (e) => {
    e.preventDefault();
    // Simulate form submission
    console.log('Requesting doc for:', url);
    setSubmitted(true);
    setTimeout(() => {
      onClose();
      setSubmitted(false);
      setUrl('');
    }, 2000);
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content glass request-modal" onClick={e => e.stopPropagation()}>
        <div className="modal-header">
          <h3>Request Documentation</h3>
          <button className="close-btn" onClick={onClose}>
            <X size={24} />
          </button>
        </div>

        {submitted ? (
          <div className="success-message">
            <div className="success-icon">✓</div>
            <p>Request sent! We'll look into it.</p>
          </div>
        ) : (
          <form onSubmit={handleSubmit} className="request-form">
            <p className="form-desc">Provide the official documentation URL you'd like us to export to PDF.</p>
            <div className="input-group glass">
              <LinkIcon size={18} className="input-icon" />
              <input 
                type="url" 
                placeholder="https://docs.example.com" 
                required 
                value={url}
                onChange={(e) => setUrl(e.target.value)}
              />
            </div>
            <button type="submit" className="request-btn glass shadow-glow">
              <Send size={18} />
              <span>Submit Request</span>
            </button>
          </form>
        )}
      </div>
    </div>
  );
};

export default RequestForm;
