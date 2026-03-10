/**
 * CloudVault - Main JavaScript
 * Smart Cloud File Backup & Recovery System
 */

// ======================
// Global Utilities
// ======================

/**
 * Display notification messages to user
 */
function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.textContent = message;

    // Style the notification
    Object.assign(notification.style, {
        position: 'fixed',
        top: '20px',
        right: '20px',
        padding: '1rem 1.5rem',
        borderRadius: '0.5rem',
        backgroundColor: type === 'success' ? '#10B981' : type === 'error' ? '#EF4444' : '#3B82F6',
        color: '#FFFFFF',
        fontWeight: '600',
        boxShadow: '0 10px 15px -3px rgba(0, 0, 0, 0.1)',
        zIndex: '9999',
        animation: 'slideInRight 0.3s ease-out',
        maxWidth: '400px'
    });

    document.body.appendChild(notification);

    // Remove after 3 seconds
    setTimeout(() => {
        notification.style.animation = 'slideOutRight 0.3s ease-out';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

/**
 * Add CSS animations for notifications
 */
const style = document.createElement('style');
style.textContent = `
    @keyframes slideInRight {
        from {
            transform: translateX(400px);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @keyframes slideOutRight {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(400px);
            opacity: 0;
        }
    }
`;
document.head.appendChild(style);

// ======================
// Form Validation
// ======================

/**
 * Validate registration form
 */
function validateRegistrationForm() {
    const form = document.getElementById('registerForm');
    if (!form) return;

    form.addEventListener('submit', (e) => {
        const passwordField = document.getElementById('password');
        const confirmPasswordField = document.getElementById('confirm-password');

        // Check if fields exist before accessing their values
        if (!passwordField || !confirmPasswordField) {
            return true;
        }

        const password = passwordField.value;
        const confirmPassword = confirmPasswordField.value;

        if (password !== confirmPassword) {
            e.preventDefault();
            showNotification('Passwords do not match!', 'error');
            return false;
        }

        if (password.length < 6) {
            e.preventDefault();
            showNotification('Password must be at least 6 characters long', 'error');
            return false;
        }

        return true;
    });
}

// ======================
// Navigation
// ======================

/**
 * Highlight active navigation link
 */
function highlightActiveNav() {
    const currentPath = window.location.pathname;
    const navLinks = document.querySelectorAll('.nav-link');

    navLinks.forEach(link => {
        const linkPath = new URL(link.href).pathname;
        if (currentPath === linkPath || currentPath.startsWith(linkPath)) {
            link.classList.add('active');
        } else {
            link.classList.remove('active');
        }
    });
}

// ======================
// Session Management
// ======================

/**
 * Check if user is authenticated
 */
async function checkAuthentication() {
    // This would normally check with your Flask backend
    // For now, it's a placeholder
    const protectedPages = ['/dashboard', '/upload', '/history'];
    const currentPath = window.location.pathname;

    // If on a protected page and not authenticated, redirect to login
    // This is handled by Flask backend, but we can add client-side checks too
}

/**
 * Handle logout
 */
function setupLogoutHandlers() {
    const logoutLinks = document.querySelectorAll('.logout-link, [href="/logout"]');

    logoutLinks.forEach(link => {
        link.addEventListener('click', async (e) => {
            e.preventDefault();

            // Simply redirect to logout (GET request)
            window.location.href = '/logout';
        });
    });
}

// ======================
// File Upload Enhancements
// ======================

/**
 * Preview file before upload
 */
function setupFilePreview() {
    const fileInput = document.getElementById('fileInput');
    if (!fileInput) return;

    fileInput.addEventListener('change', (e) => {
        const file = e.target.files[0];
        if (file) {
            console.log('File selected:', file.name, 'Size:', file.size);
        }
    });
}

/**
 * Validate file size and type
 */
function validateFile(file) {
    const maxSize = 100 * 1024 * 1024; // 100MB

    if (file.size > maxSize) {
        showNotification('File size exceeds 100MB limit', 'error');
        return false;
    }

    return true;
}

// ======================
// History Page Enhancements
// ======================

/**
 * Delete confirmations are handled in history.html inline onClick
 * This function is kept for potential future use
 */
function setupDeleteConfirmations() {
    // Delete confirmations are now handled inline in history.html
    // No additional event listeners needed to avoid conflicts
}

// ======================
// Smooth Scrolling
// ======================

/**
 * Add smooth scrolling to anchor links
 */
function setupSmoothScrolling() {
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
}

// ======================
// Loading States
// ======================

/**
 * Show loading spinner
 */
function showLoading(button) {
    if (!button) return;

    const originalText = button.innerHTML;
    button.dataset.originalText = originalText;
    button.disabled = true;
    button.innerHTML = `
        <svg class="spinner" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="width: 20px; height: 20px;">
            <circle cx="12" cy="12" r="10"/>
        </svg>
        Loading...
    `;
}

/**
 * Hide loading spinner
 */
function hideLoading(button) {
    if (!button) return;

    button.disabled = false;
    button.innerHTML = button.dataset.originalText || 'Submit';
}

// ======================
// Form Submission Handlers
// ======================

/**
 * Handle form submissions with AJAX (optional enhancement)
 */
function setupAjaxForms() {
    const forms = document.querySelectorAll('form[data-ajax="true"]');

    forms.forEach(form => {
        form.addEventListener('submit', async (e) => {
            e.preventDefault();

            const submitButton = form.querySelector('button[type="submit"]');
            showLoading(submitButton);

            const formData = new FormData(form);
            const action = form.getAttribute('action');
            const method = form.getAttribute('method') || 'POST';

            try {
                const response = await fetch(action, {
                    method: method,
                    body: formData
                });

                if (response.ok) {
                    const data = await response.json();
                    showNotification(data.message || 'Success!', 'success');

                    // Redirect if specified
                    if (data.redirect) {
                        setTimeout(() => {
                            window.location.href = data.redirect;
                        }, 1000);
                    }
                } else {
                    const error = await response.json();
                    showNotification(error.message || 'An error occurred', 'error');
                }
            } catch (error) {
                console.error('Form submission error:', error);
                showNotification('Network error. Please try again.', 'error');
            } finally {
                hideLoading(submitButton);
            }
        });
    });
}

// ======================
// Keyboard Shortcuts
// ======================

/**
 * Setup keyboard shortcuts
 */
function setupKeyboardShortcuts() {
    document.addEventListener('keydown', (e) => {
        // Ctrl/Cmd + K = Focus search (if exists)
        if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
            e.preventDefault();
            const searchInput = document.querySelector('input[type="search"]');
            if (searchInput) searchInput.focus();
        }

        // Escape = Close modals (if exists)
        if (e.key === 'Escape') {
            const modals = document.querySelectorAll('.modal');
            modals.forEach(modal => modal.style.display = 'none');
        }
    });
}

// ======================
// Accessibility Enhancements
// ======================

/**
 * Add focus indicators for keyboard navigation
 */
function enhanceAccessibility() {
    // Add visible focus indicators
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Tab') {
            document.body.classList.add('keyboard-navigation');
        }
    });

    document.addEventListener('mousedown', () => {
        document.body.classList.remove('keyboard-navigation');
    });
}

// ======================
// Performance Monitoring
// ======================

/**
 * Log page load performance
 */
function monitorPerformance() {
    if ('performance' in window) {
        window.addEventListener('load', () => {
            setTimeout(() => {
                const perfData = performance.getEntriesByType('navigation')[0];
                console.log('Page Load Time:', perfData.loadEventEnd - perfData.fetchStart, 'ms');
            }, 0);
        });
    }
}

// ======================
// Initialize All Features
// ======================

/**
 * Initialize application on DOM ready
 */
document.addEventListener('DOMContentLoaded', () => {
    // Core functionality
    validateRegistrationForm();
    highlightActiveNav();
    setupLogoutHandlers();
    setupFilePreview();
    setupDeleteConfirmations();
    setupSmoothScrolling();
    setupAjaxForms();
    setupKeyboardShortcuts();
    enhanceAccessibility();

    // Performance monitoring (browser-safe)
    monitorPerformance();

    console.log('CloudVault initialized successfully');
});

// ======================
// Error Handling
// ======================

/**
 * Global error handler
 */
window.addEventListener('error', (e) => {
    console.error('Global error:', e.error);
    // In production, you might want to send errors to a logging service
});

/**
 * Handle unhandled promise rejections
 */
window.addEventListener('unhandledrejection', (e) => {
    console.error('Unhandled promise rejection:', e.reason);
    // In production, you might want to send errors to a logging service
});

// ======================
// Export for Module Usage (if needed)
// ======================

if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        showNotification,
        validateFile,
        showLoading,
        hideLoading
    };
}

