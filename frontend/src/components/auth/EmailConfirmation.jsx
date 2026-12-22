import { useState, useEffect } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import api from '../../lib/api';

function EmailConfirmation() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const [status, setStatus] = useState('confirming'); // confirming, success, error
  const [message, setMessage] = useState('');

  useEffect(() => {
    const confirmEmail = async () => {
      const token = searchParams.get('token');
      
      if (!token) {
        setStatus('error');
        setMessage('Invalid confirmation link');
        return;
      }

      try {
        const response = await api.get(`/api/auth/confirm-email?token=${token}`);
        setStatus('success');
        setMessage(response.data.message || 'You can log in now.');
        
        // Redirect to login after 3 seconds
        setTimeout(() => {
          navigate('/login');
        }, 3000);
      } catch (error) {
        setStatus('error');
        setMessage(
          error.response?.data?.detail || 
          'Failed to confirm email. The link may be invalid or expired.'
        );
      }
    };

    confirmEmail();
  }, [searchParams, navigate]);

  return (
    <div className="auth-card">
      <span className="nav-brand">XaNote</span>

      {status === 'confirming' && <p>Confirming your email…</p>}

      {status === 'success' && (
        <>
          <h1>Email confirmed</h1>
          <p>{message}</p>
          <p>Taking you to login.</p>
        </>
      )}

      {status === 'error' && (
        <>
          <h1>Confirmation failed</h1>
          <p className="error-message">{message}</p>
          <button className="btn btn-primary" onClick={() => navigate('/login')}>
            Go to login
          </button>
        </>
      )}
    </div>
  );
}

export default EmailConfirmation;
