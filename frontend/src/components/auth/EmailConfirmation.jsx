import { useState, useEffect } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import api from '../../lib/api';
import './EmailConfirmation.css';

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
        setMessage(response.data.message || 'Email confirmed successfully!');
        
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
    <div className="email-confirmation-container">
      <div className="email-confirmation-card">
        {status === 'confirming' && (
          <>
            <div className="spinner"></div>
            <h2>Confirming your email...</h2>
            <p>Please wait while we verify your email address.</p>
          </>
        )}
        
        {status === 'success' && (
          <>
            <div className="success-icon">✓</div>
            <h2>Email Confirmed!</h2>
            <p>{message}</p>
            <p className="redirect-message">Redirecting to login page...</p>
          </>
        )}
        
        {status === 'error' && (
          <>
            <div className="error-icon">✕</div>
            <h2>Confirmation Failed</h2>
            <p>{message}</p>
            <button 
              className="btn-primary"
              onClick={() => navigate('/login')}
            >
              Go to Login
            </button>
          </>
        )}
      </div>
    </div>
  );
}

export default EmailConfirmation;
