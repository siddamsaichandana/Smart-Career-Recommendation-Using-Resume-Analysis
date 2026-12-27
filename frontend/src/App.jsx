import React, { useState } from 'react';
import ResumeUpload from './components/ResumeUpload';
import QASection from './components/QASection';
import ATSAnalysis from './components/ATSAnalysis';
import SkillGap from './components/SkillGap';
import JobRecommendations from './components/JobRecommendations';

export default function App() {
  const [step, setStep] = useState('upload'); // 'upload' | 'qa' | 'results'
  const [threadId, setThreadId] = useState(null);
  const [questions, setQuestions] = useState([]);
  const [openaiKey, setOpenaiKey] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [results, setResults] = useState(null);

  // Step 1: Upload resume and trigger LangGraph parsing + QA generation
  const handleUpload = async ({ file, targetRole, preferences, openaiKey: key }) => {
    setIsLoading(true);
    setOpenaiKey(key);
    
    const formData = new FormData();
    formData.append('file', file);
    formData.append('target_role', targetRole);
    formData.append('preferences', preferences);

    const headers = {};
    if (key.trim()) {
      headers['X-OpenAI-Key'] = key.trim();
    }

    try {
      const response = await fetch('/api/upload', {
        method: 'POST',
        headers,
        body: formData
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to upload and parse resume.');
      }

      const data = await response.json();
      setThreadId(data.thread_id);
      setQuestions(data.questions);
      setStep('qa');
    } catch (err) {
      alert(`Error: ${err.message}`);
    } finally {
      setIsLoading(false);
    }
  };

  // Step 2: Submit clarifying answers and resume LangGraph for final report
  const handleQASubmit = async (answersPayload) => {
    setIsLoading(true);

    const headers = {
      'Content-Type': 'application/json'
    };
    if (openaiKey.trim()) {
      headers['X-OpenAI-Key'] = openaiKey.trim();
    }

    try {
      const response = await fetch('/api/submit-answers', {
        method: 'POST',
        headers,
        body: JSON.stringify({
          thread_id: threadId,
          qa_answers: answersPayload
        })
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to process answers.');
      }

      const data = await response.json();
      setResults(data);
      setStep('results');
    } catch (err) {
      alert(`Error: ${err.message}`);
    } finally {
      setIsLoading(false);
    }
  };

  const handleReset = () => {
    setStep('upload');
    setThreadId(null);
    setQuestions([]);
    setOpenaiKey('');
    setResults(null);
  };

  return (
    <div className="app-container">
      
      {/* Title Header */}
      <header className="glow-header">
        <h1>Smart Career Recommendation using Resume Analysis</h1>
        {/* <p>
          Powered by <strong>LangGraph Orchestrator</strong> & <strong>Model Context Protocol (MCP)</strong>. Fast, transparent agentic analysis with human clarifying cycles.
        </p> */}
      </header>

      {/* Progressive Step Progress Indicator */}
      <div className="steps-container">
        <div className={`step-bubble ${step === 'upload' ? 'active' : ''} ${step !== 'upload' ? 'completed' : ''}`}>
          <span>1</span> Upload Resume
        </div>
        <div className={`step-divider ${step !== 'upload' ? 'active' : ''}`} />
        
        <div className={`step-bubble ${step === 'qa' ? 'active' : ''} ${step === 'results' ? 'completed' : ''}`}>
          <span>2</span> Clarify Doubts (HITL)
        </div>
        <div className={`step-divider ${step === 'results' ? 'active' : ''}`} />
        
        <div className={`step-bubble ${step === 'results' ? 'active' : ''}`}>
          <span>3</span> Core Analysis
        </div>
      </div>

      {/* Main Flow Grid */}
      <main>
        {isLoading && step !== 'qa' && (
          <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', minHeight: '300px', gap: '1rem' }}>
            <span className="upload-icon" style={{ fontSize: '3rem', animation: 'pulseGlow 1.5s infinite' }}>⚙️</span>
            <h3 style={{ fontSize: '1.25rem', fontFamily: 'var(--font-heading)' }}>Running LangGraph Agentic Pipeline...</h3>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>Orchestrating agents, saving checkpoint states to SQLite.</p>
          </div>
        )}

        {!isLoading && step === 'upload' && (
          <ResumeUpload onUpload={handleUpload} isLoading={isLoading} />
        )}

        {step === 'qa' && (
          <QASection questions={questions} onSubmit={handleQASubmit} isLoading={isLoading} />
        )}

        {step === 'results' && results && (
          <div className="dashboard-grid">
            
            {/* Column 1: ATS evaluation */}
            <div>
              <ATSAnalysis
                score={results.ats.score}
                improvements={results.ats.improvements}
                changes={results.ats.changes}
              />
            </div>

            {/* Column 2: Skill Gaps and course recommendations */}
            <div>
              <SkillGap
                currentSkills={results.skills.current_skills}
                missingSkills={results.skills.missing_skills}
                recommendations={results.skills.recommendations}
              />
            </div>

            {/* Full Row Span: Job openings matching */}
            <div className="full-width-span">
              <JobRecommendations jobs={results.jobs} />
            </div>

            {/* Footer Control Panel */}
            <div className="full-width-span" style={{ display: 'flex', justifyContent: 'center', marginTop: '1rem' }}>
              <button onClick={handleReset} className="btn btn-secondary" style={{ padding: '0.8rem 2.5rem', fontWeight: '700' }}>
                Analyze New Resume
              </button>
            </div>

          </div>
        )}
      </main>
    </div>
  );
}
