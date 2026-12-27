import React, { useState } from 'react';

export default function JobRecommendations({ jobs }) {
  const [appliedJobs, setAppliedJobs] = useState({});

  const handleApply = (jobId) => {
    setAppliedJobs((prev) => ({ ...prev, [jobId]: true }));
  };

  return (
    <div className="glass-panel">
      <h3 style={{ fontSize: '1.4rem', fontFamily: 'var(--font-heading)', marginBottom: '1.5rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
        <span style={{ fontSize: '1.25rem' }}></span> Tailored Job Openings & Match Analytics
      </h3>
      
      <p style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', marginBottom: '1.5rem' }}>
        We mapped your technical skills and preference criteria against active opportunities. Here are the top matched positions:
      </p>

      {jobs.length > 0 ? (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          {jobs.map((job) => {
            const hasApplied = appliedJobs[job.id];
            
            // Score color thresholds
            let matchColor = '#f43f5e'; // Red
            if (job.match_percentage >= 80) matchColor = '#10b981'; // Green
            else if (job.match_percentage >= 60) matchColor = '#f59e0b'; // Amber

            return (
              <div
                key={job.id}
                className="item-card"
                style={{
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '1rem',
                  background: 'rgba(255, 255, 255, 0.015)',
                  borderLeft: `4px solid ${matchColor}`,
                  padding: '1.5rem',
                  margin: 0
                }}
              >
                {/* Job Card Header */}
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '1rem' }}>
                  <div>
                    <h4 style={{ fontSize: '1.15rem', fontWeight: '700', color: 'var(--text-primary)', marginBottom: '0.25rem' }}>
                      {job.title}
                    </h4>
                    <p style={{ fontSize: '0.9rem', color: 'var(--primary)', fontWeight: '600', marginBottom: '0.5rem' }}>
                      {job.company} • <span style={{ color: 'var(--text-secondary)', fontWeight: '400' }}>{job.location}</span>
                    </p>
                    <span style={{
                      background: 'rgba(255,255,255,0.04)',
                      color: 'var(--text-muted)',
                      padding: '0.2rem 0.5rem',
                      borderRadius: '4px',
                      fontSize: '0.8rem',
                      fontWeight: '600'
                    }}>
                       {job.salary}
                    </span>
                  </div>

                  <span className="badge badge-match" style={{
                    borderColor: `${matchColor}30`,
                    background: `${matchColor}10`,
                    color: matchColor,
                    padding: '0.4rem 0.8rem'
                  }}>
                     {job.match_percentage}% Match
                  </span>
                </div>

                {/* Match Analysis Columns */}
                <div style={{
                  display: 'grid',
                  gridTemplateColumns: '1fr',
                  gap: '1rem',
                  background: 'rgba(0,0,0,0.2)',
                  padding: '1rem',
                  borderRadius: '0.75rem',
                  marginTop: '0.5rem'
                }}>
                  {/* Why You Fit */}
                  <div>
                    <h5 style={{ fontSize: '0.8rem', textTransform: 'uppercase', color: 'var(--accent-teal)', letterSpacing: '0.05em', marginBottom: '0.35rem', fontWeight: '700' }}>
                      Why You Fit
                    </h5>
                    <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', lineHeight: '1.4' }}>
                      {job.why_fit}
                    </p>
                  </div>

                  {/* What You're Missing */}
                  <div>
                    <h5 style={{ fontSize: '0.8rem', textTransform: 'uppercase', color: 'var(--accent-amber)', letterSpacing: '0.05em', marginBottom: '0.35rem', fontWeight: '700' }}>
                      What to Review / Missing
                    </h5>
                    <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', lineHeight: '1.4' }}>
                      {job.what_missing}
                    </p>
                  </div>
                </div>

                {/* Apply Button */}
                <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: '0.5rem' }}>
                  <button
                    className={`btn ${hasApplied ? 'btn-secondary' : 'btn-primary'}`}
                    style={{ padding: '0.5rem 1.25rem', fontSize: '0.85rem' }}
                    onClick={() => handleApply(job.id)}
                    disabled={hasApplied}
                  >
                    {hasApplied ? '✓ Application Submitted' : 'Quick Apply Now'}
                  </button>
                </div>

              </div>
            );
          })}
        </div>
      ) : (
        <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', fontStyle: 'italic' }}>
          No jobs recommendations found matching preferences.
        </p>
      )}
    </div>
  );
}
