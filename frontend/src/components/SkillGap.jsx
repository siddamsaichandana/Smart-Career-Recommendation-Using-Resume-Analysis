import React from 'react';

export default function SkillGap({ currentSkills, missingSkills, recommendations }) {
  return (
    <div className="glass-panel" style={{ height: '100%' }}>
      <h3 style={{ fontSize: '1.4rem', fontFamily: 'var(--font-heading)', marginBottom: '1.5rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
        <span style={{ fontSize: '1.25rem' }}>🎓</span> Skill Gap & Learning Pathway
      </h3>

      {/* Skills Pill Sections */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem', marginBottom: '2rem' }}>
        
        {/* Recognized Skills */}
        <div>
          <h4 style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', textTransform: 'uppercase', letterSpacing: '0.05em', marginBottom: '0.6rem' }}>
            Recognized Skills
          </h4>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
            {currentSkills.length > 0 ? (
              currentSkills.map((skill, index) => (
                <span
                  key={index}
                  style={{
                    background: 'rgba(16, 185, 129, 0.08)',
                    color: 'var(--accent-emerald)',
                    border: '1px solid rgba(16, 185, 129, 0.2)',
                    padding: '0.35rem 0.75rem',
                    borderRadius: '8px',
                    fontSize: '0.85rem',
                    fontWeight: '600'
                  }}
                >
                  ✓ {skill}
                </span>
              ))
            ) : (
              <span style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>None detected yet.</span>
            )}
          </div>
        </div>

        {/* Missing Skills */}
        <div>
          <h4 style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', textTransform: 'uppercase', letterSpacing: '0.05em', marginBottom: '0.6rem' }}>
            Identified Skill Gaps
          </h4>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
            {missingSkills.length > 0 ? (
              missingSkills.map((skill, index) => (
                <span
                  key={index}
                  style={{
                    background: 'rgba(244, 63, 94, 0.08)',
                    color: 'var(--accent-rose)',
                    border: '1px solid rgba(244, 63, 94, 0.2)',
                    padding: '0.35rem 0.75rem',
                    borderRadius: '8px',
                    fontSize: '0.85rem',
                    fontWeight: '600'
                  }}
                >
                  + {skill}
                </span>
              ))
            ) : (
              <span style={{
                background: 'rgba(16, 185, 129, 0.1)',
                color: 'var(--accent-emerald)',
                padding: '0.35rem 0.75rem',
                borderRadius: '8px',
                fontSize: '0.85rem',
                fontWeight: '600'
              }}>
                🎉 No gaps! All core skills present.
              </span>
            )}
          </div>
        </div>

      </div>

      {/* Course Recommendations */}
      <div>
        <h4 style={{ fontSize: '0.95rem', fontWeight: '700', marginBottom: '1rem', color: 'var(--text-primary)' }}>
          Recommended Learning Resources
        </h4>
        
        {recommendations.length > 0 ? (
          <div className="card-list">
            {recommendations.map((course, index) => {
              const isYoutube = course.platform.toLowerCase() === 'youtube';
              return (
                <div key={index} className="item-card" style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: '1rem' }}>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.25rem' }}>
                      <span style={{ fontSize: '0.75rem', color: 'var(--primary)', fontWeight: '700', textTransform: 'uppercase' }}>
                        {course.skill} Course
                      </span>
                      <h5 style={{ fontSize: '0.95rem', fontWeight: '600', color: 'var(--text-primary)', lineHeight: '1.4' }}>
                        {course.title}
                      </h5>
                      <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                        Instructor/Provider: {course.provider}
                      </span>
                    </div>
                    
                    <span className={`badge ${isYoutube ? 'badge-youtube' : 'badge-udemy'}`}>
                      {course.platform}
                    </span>
                  </div>

                  <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: '0.25rem' }}>
                    <a
                      href={course.link}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="btn btn-secondary"
                      style={{ padding: '0.4rem 1rem', fontSize: '0.8rem', textDecoration: 'none' }}
                    >
                      Start Learning ↗
                    </a>
                  </div>
                </div>
              );
            })}
          </div>
        ) : (
          <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', fontStyle: 'italic' }}>
            No recommendations required.
          </p>
        )}
      </div>
    </div>
  );
}
