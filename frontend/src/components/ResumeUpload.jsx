import React, { useState, useRef } from 'react';

export default function ResumeUpload({ onUpload, isLoading }) {
  const [file, setFile] = useState(null);
  const [targetRole, setTargetRole] = useState('');
  const [preferences, setPreferences] = useState('');
  const [isDragging, setIsDragging] = useState(false);
  const fileInputRef = useRef(null);

  const handleDragOver = (e) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = () => {
    setIsDragging(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      validateAndSetFile(e.dataTransfer.files[0]);
    }
  };

  const handleFileSelect = (e) => {
    if (e.target.files && e.target.files[0]) {
      validateAndSetFile(e.target.files[0]);
    }
  };

  const validateAndSetFile = (selectedFile) => {
    const ext = selectedFile.name.split('.').pop().toLowerCase();
    if (ext === 'pdf' || ext === 'txt') {
      setFile(selectedFile);
    } else {
      alert('Only PDF and TXT files are supported.');
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!file) {
      alert('Please upload a resume first.');
      return;
    }
    if (!targetRole.trim()) {
      alert('Please specify a target role.');
      return;
    }
    onUpload({ file, targetRole, preferences, openaiKey: '' });
  };

  return (
    <div className="glass-panel pulse-glow" style={{ maxWidth: '650px', margin: '0 auto' }}>
      <h3 style={{ fontSize: '1.5rem', marginBottom: '1.5rem', textAlign: 'center', fontFamily: 'var(--font-heading)' }}>
        Upload Your Resume
      </h3>

      <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
        
        {/* Drag and Drop Zone */}
        <div
          className={`upload-zone ${isDragging ? 'dragging' : ''}`}
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
          onClick={() => fileInputRef.current.click()}
        >
          <input
            type="file"
            ref={fileInputRef}
            onChange={handleFileSelect}
            accept=".pdf,.txt"
            style={{ display: 'none' }}
          />
          <div className="upload-icon">📄</div>
          {file ? (
            <div style={{ textAlign: 'center' }}>
              <p style={{ fontWeight: '600', color: 'var(--text-primary)', marginBottom: '0.25rem' }}>
                {file.name}
              </p>
              <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>
                {(file.size / 1024).toFixed(1)} KB · Click or drag to replace
              </p>
            </div>
          ) : (
            <div style={{ textAlign: 'center' }}>
              <p style={{ fontWeight: '600', color: 'var(--text-primary)', marginBottom: '0.25rem' }}>
                Drag & drop your resume here
              </p>
              <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>
                PDF or TXT format
              </p>
            </div>
          )}
        </div>

        {/* Target Job Role */}
        <div>
          <label style={{ display: 'block', fontSize: '0.9rem', fontWeight: '600', marginBottom: '0.5rem', color: 'var(--text-secondary)' }}>
            Target Job Role *
          </label>
          <input
            type="text"
            className="form-input"
            placeholder="e.g. React Developer"
            value={targetRole}
            onChange={(e) => setTargetRole(e.target.value)}
            required
          />
        </div>

        {/* User Preferences */}
        <div>
          <label style={{ display: 'block', fontSize: '0.9rem', fontWeight: '600', marginBottom: '0.5rem', color: 'var(--text-secondary)' }}>
            Job Preferences
          </label>
          <input
            type="text"
            className="form-input"
            placeholder="e.g. Remote, Full-Time"
            value={preferences}
            onChange={(e) => setPreferences(e.target.value)}
          />
        </div>

        {/* Submit button */}
        <button
          type="submit"
          className="btn btn-primary"
          style={{ width: '100%', padding: '1rem', marginTop: '0.5rem' }}
          disabled={isLoading}
        >
          {isLoading ? (
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <span className="upload-icon" style={{ fontSize: '1rem', margin: 0, animation: 'pulseGlow 1s infinite' }}>⏳</span>
              Analyzing...
            </div>
          ) : (
            'Start Analysis'
          )}
        </button>

      </form>
    </div>
  );
}
