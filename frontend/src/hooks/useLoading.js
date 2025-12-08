import { useState, useCallback } from 'react';

/**
 * Custom hook for managing loading states
 * @returns {Object} { isLoading, startLoading, stopLoading, withLoading }
 */
export function useLoading(initialState = false) {
  const [isLoading, setIsLoading] = useState(initialState);

  const startLoading = useCallback(() => {
    setIsLoading(true);
  }, []);

  const stopLoading = useCallback(() => {
    setIsLoading(false);
  }, []);

  /**
   * Wraps an async function with loading state management
   * @param {Function} asyncFn - Async function to wrap
   * @returns {Function} Wrapped function
   */
  const withLoading = useCallback((asyncFn) => {
    return async (...args) => {
      startLoading();
      try {
        const result = await asyncFn(...args);
        return result;
      } finally {
        stopLoading();
      }
    };
  }, [startLoading, stopLoading]);

  return {
    isLoading,
    startLoading,
    stopLoading,
    withLoading
  };
}

/**
 * Custom hook for managing multiple loading states
 * @returns {Object} { loadingStates, setLoading, isAnyLoading }
 */
export function useMultipleLoading() {
  const [loadingStates, setLoadingStates] = useState({});

  const setLoading = useCallback((key, value) => {
    setLoadingStates(prev => ({
      ...prev,
      [key]: value
    }));
  }, []);

  const isAnyLoading = Object.values(loadingStates).some(state => state);

  return {
    loadingStates,
    setLoading,
    isAnyLoading
  };
}
