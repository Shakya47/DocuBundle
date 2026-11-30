import React from 'react';
import { X, Download, ExternalLink } from 'lucide-react';

const DocModal = ({ doc, onClose }) => {
  if (!doc) return null;

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content glass" onClick={e => e.stopPropagation()}>
        <div className="modal-header">
          <div className="modal-title">
            <h3>{doc.name}</h3>
            <p>{doc.version || 'Latest Version'}</p>
          </div>
          <button className="close-btn" onClick={onClose}>
            <X size={24} />
          </button>
        </div>
        
        <div className="modal-body">
          <div className="pdf-viewer glass">
            <object
              data={doc.pdfUrl}
              type="application/pdf"
              width="100%"
              height="100%"
            >
              <div className="pdf-fallback">
                <p>Unable to display PDF preview.</p>
                <a href={doc.pdfUrl} target="_blank" rel="noopener noreferrer" className="request-btn glass">
                  <ExternalLink size={18} />
                  <span>Open in New Tab</span>
                </a>
              </div>
            </object>
          </div>
        </div>

        <div className="modal-footer">
          <a href={doc.pdfUrl} download className="request-btn glass shadow-glow">
            <Download size={18} />
            <span>Download PDF</span>
          </a>
        </div>
      </div>
    </div>
  );
};

export default DocModal;
