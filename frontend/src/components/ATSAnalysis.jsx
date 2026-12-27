import React from 'react';

export default function ATSAnalysis({ score, improvements, changes }) {
  // SVG Circumference for dashoffset calculation
  const circumference = 440;
  // Calculate dash offset representing percentage
  const strokeDashoffset = circumference - (score / 100) * circumference;

  // Set colors based on score performance
  let scoreColor = 'var(--accent-rose)';
  let scoreText = 'Poor Match';
  if (score >= 80) {
    scoreColor = 'var(--accent-emerald)';
    scoreText = 'Strong Match';
  } else if (score >= 60) {
    scoreColor = 'var(--accent-amber)';
    scoreText = 'Moderate Match';
  }

  return (
    <div className="glass-panel" style={{ height: '100%' }}>
      <h3 style={{ fontSize: '1.4rem', fontFamily: 'var(--font-heading)', marginBottom: '1.5rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
        <span style={{ fontSize: '1.25rem' }}></span> ATS Score & Alignment Analysis
      </h3>

      <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', marginBottom: '2rem' }}>
        
        {/* Animated Radial Score Dial */}
        <div className="ats-radial-container">
          <svg className="ats-radial-svg" viewBox="0 0 160 160">
            <defs>
              <linearGradient id="atsGrad" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stopColor="#8b5cf6" />
                <stop offset="50%" stopColor="#6366f1" />
                <stop offset="100%" stopColor="#06b6d4" />
              </linearGradient>
            </defs>
            <circle className="ats-radial-bg" cx="80" cy="80" r="70" />
            <circle
              className="ats-radial-bar"
              cx="80"
              cy="80"
              r="70"
              style={{ strokeDashoffset }}
            />
          </svg>
          <div className="ats-score-text">
            <span className="ats-score-num">{score}%</span>
            <span className="ats-score-label" style={{ color: scoreColor }}>{scoreText}</span>
          </div>
        </div>

        <p style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', textAlign: 'center', maxWidth: '320px', lineHeight: '1.4' }}>
          This score represents structural keyword compliance and role relevance parsed from your resume and clarified answers.
        </p>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
        
        {/* Things to Improve Section */}
        <div style={{ background: 'rgba(99, 102, 241, 0.02)', padding: '1.25rem', borderRadius: '0.75rem', border: '1px solid rgba(99, 102, 241, 0.1)' }}>
          <h4 style={{ fontSize: '0.95rem', fontWeight: '700', color: 'var(--primary)', marginBottom: '0.75rem', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
            <span></span> Recommended Improvements
          </h4>
          <ul style={{ paddingLeft: '1.2rem', display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
            {improvements.map((item, index) => (
              <li key={index} style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', lineHeight: '1.4' }}>
                {item}
              </li>
            ))}
          </ul>
        </div>

        {/* What Needs to be Changed Section */}
        <div style={{ background: 'rgba(244, 63, 94, 0.02)', padding: '1.25rem', borderRadius: '0.75rem', border: '1px solid rgba(244, 63, 94, 0.1)' }}>
          <h4 style={{ fontSize: '0.95rem', fontWeight: '700', color: 'var(--accent-rose)', marginBottom: '0.75rem', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
            <span></span> Critical Changes Needed
          </h4>
          <ul style={{ paddingLeft: '1.2rem', display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
            {changes.map((item, index) => (
              <li key={index} style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', lineHeight: '1.4' }}>
                {item}
              </li>
            ))}
          </ul>
        </div>

      </div>
    </div>
  );
}
