/**
 * Helper function to get button class with loading state
 * @param {string} baseClass - Base CSS class for the button
 * @param {boolean} isLoading - Whether the button is in loading state
 * @param {string} additionalClasses - Additional CSS classes
 * @returns {string} Combined class names
 */
export const getButtonClass = (baseClass, isLoading, additionalClasses = '') => {
  const classes = [baseClass];
  
  if (isLoading) {
    classes.push('btn-loading');
  }
  
  if (additionalClasses) {
    classes.push(additionalClasses);
  }
  
  return classes.join(' ');
};

/**
 * Helper function to get button props with loading state
 * @param {boolean} isLoading - Whether the button is in loading state
 * @returns {object} Button props
 */
export const getLoadingButtonProps = (isLoading) => ({
  disabled: isLoading,
  'aria-busy': isLoading,
  'aria-live': isLoading ? 'polite' : undefined
});
