// Simple toast notification system
class ToastManager {
  constructor() {
    this.listeners = [];
  }

  subscribe(listener) {
    this.listeners.push(listener);
    return () => {
      this.listeners = this.listeners.filter(l => l !== listener);
    };
  }

  notify(message, type = 'info', duration = 3000) {
    const toast = {
      id: Date.now() + Math.random(),
      message,
      type, // 'success', 'error', 'info', 'warning'
      duration
    };

    this.listeners.forEach(listener => listener(toast));
  }

  success(message, duration) {
    this.notify(message, 'success', duration);
  }

  error(message, duration) {
    this.notify(message, 'error', duration);
  }

  info(message, duration) {
    this.notify(message, 'info', duration);
  }

  warning(message, duration) {
    this.notify(message, 'warning', duration);
  }
}

export const toast = new ToastManager();
