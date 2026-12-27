import React, { useState } from 'react';

export default function QASection({ questions, onSubmit, isLoading }) {
  // Track state for user answers: { questionId: answerText }
  const [answers, setAnswers] = useState(
    questions.reduce((acc, q) => ({ ...acc, [q.id]: '' }), {})
  );

  // Track state for toggled proof popovers: { questionId: boolean }
  const [showProofs, setShowProofs] = useState({});

  const handleAnswerChange = (id, value) => {
    setAnswers((prev) => ({ ...prev, [id]: value }));
  };

  const toggleProof = (id) => {
    setShowProofs((prev) => ({ ...prev, [id]: !prev[id] }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    
    // Format answers for API delivery
    const answersPayload = questions.map((q) => ({
      id: q.id,
      question: q.question,
      answer: answers[q.id].trim() || 'No clarification provided.'
    }));

    onSubmit(answersPayload);
  };

  return (
    <div className="glass-panel" style={{ maxWidth: '800px', margin: '0 auto' }}>
      <div style={{ textAlign: 'center', marginBottom: '2rem' }}>
        <span className="badge" style={{ background: 'rgba(245, 158, 11, 0.15)', color: 'var(--accent-amber)', border: '1px solid rgba(245, 158, 11, 0.3)', marginBottom: '0.75rem' }}>
          Human-in-the-Loop checkpoint active
        </span>
        <h3 style={{ fontSize: '1.75rem', fontFamily: 'var(--font-heading)', marginBottom: '0.5rem' }}>
          Clarification Interview (Doubts & Verification)
        </h3>
        <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem' }}>
          The parsing agent has scanned your profile and identified some gaps or doubts. Clarifying these answers helps calculate your final ATS match score and job fits.
        </p>
      </div>

      <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
        {questions.map((q, idx) => (
          <div key={q.id} className="glass-panel qa-card" style={{ padding: '1.5rem', margin: 0 }}>
            <div className="qa-card-header">
              <div style={{ display: 'flex', gap: '0.75rem', alignItems: 'flex-start' }}>
                <span style={{ 
                  background: 'rgba(245, 158, 11, 0.1)', 
                  color: 'var(--accent-amber)', 
                  padding: '0.2rem 0.5rem', 
                  borderRadius: '4px',
                  fontSize: '0.8rem',
                  fontWeight: '700',
                  marginTop: '0.1rem'
                }}>
                  {idx + 1}
                </span>
                <div>
                  <h4 style={{ fontSize: '1rem', fontWeight: '600', color: 'var(--text-primary)', marginBottom: '0.25rem', lineHeight: '1.4' }}>
                    {q.question}
                  </h4>
                  {q.reason && (
                    <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', fontStyle: 'italic' }}>
                      Reason: {q.reason}
                    </p>
                  )}
                </div>
              </div>

              {/* The "i" button giving exact line proof context in the resume */}
              <button
                type="button"
                className="proof-btn"
                title="Click to view exact resume reference proof"
                onClick={() => toggleProof(q.id)}
              >
                i
              </button>
            </div>

            {/* Exact resume proof context popup */}
            {showProofs[q.id] && (
              <div className="proof-popover">
                <strong>🔍 Exact Resume Citation Proof:</strong>
                <p>"{q.proof_context || 'Heuristically extracted from resume profile.'}"</p>
              </div>
            )}

            {/* Answer Input */}
            <div style={{ marginTop: '1rem' }}>
              <textarea
                className="form-input"
                rows={3}
                placeholder="Clarify this point (e.g. list your commercial experience, methodologies, or project tools related to this)..."
                value={answers[q.id]}
                onChange={(e) => handleAnswerChange(q.id, e.target.value)}
                style={{ resize: 'vertical', minHeight: '80px' }}
              />
            </div>
          </div>
        ))}

        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: '1rem', gap: '1rem' }}>
          <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>
            All questions are persisted dynamically in the SQLite database checkpointer.
          </p>
          <button
            type="submit"
            className="btn btn-primary"
            disabled={isLoading}
            style={{ minWidth: '220px' }}
          >
            {isLoading ? 'Resuming LangGraph...' : 'Submit Answers & Analyze'}
          </button>
        </div>
      </form>
    </div>
  );
}
