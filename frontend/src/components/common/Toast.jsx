import { useState, useEffect } from 'react';
import { toast } from '../../utils/toast';
import './Toast.css';

function Toast() {
  const [toasts, setToasts] = useState([]);

  useEffect(() => {
    const unsubscribe = toast.subscribe((newToast) => {
      setToasts(prev => [...prev, newToast]);

      // Auto-remove toast after duration
      setTimeout(() => {
        setToasts(prev => prev.filter(t => t.id !== newToast.id));
      }, newToast.duration);
    });

    return unsubscribe;
  }, []);

  const removeToast = (id) => {
    setToasts(prev => prev.filter(t => t.id !== id));
  };

  if (toasts.length === 0) return null;

  // Helper to safely render message
  const renderMessage = (message) => {
    if (typeof message === 'string') {
      return message;
    }
    if (typeof message === 'object' && message !== null) {
      // If it's an object, try to extract a meaningful message
      if (message.msg) return message.msg;
      if (message.message) return message.message;
      if (message.detail) return typeof message.detail === 'string' ? message.detail : 'An error occurred';
      return 'An error occurred. Please try again.';
    }
    return String(message);
  };

  return (
    <div className="toast-container">
      {toasts.map(t => (
        <div 
          key={t.id} 
          className={`toast toast-${t.type}`}
          onClick={() => removeToast(t.id)}
        >
          <div className="toast-content">
            <span className="toast-icon">
              {t.type === 'success' && '✓'}
              {t.type === 'error' && '✕'}
              {t.type === 'warning' && '⚠'}
              {t.type === 'info' && 'ℹ'}
            </span>
            <span className="toast-message">{renderMessage(t.message)}</span>
          </div>
          <button 
            className="toast-close"
            onClick={(e) => {
              e.stopPropagation();
              removeToast(t.id);
            }}
            aria-label="Close"
          >
            ×
          </button>
        </div>
      ))}
    </div>
  );
}

export default Toast;
