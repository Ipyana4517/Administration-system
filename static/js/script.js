// ==================== PASSWORD VALIDATION ====================

const passwordInput = document.getElementById('password');
const confirmPasswordInput = document.getElementById('confirm_password');
const passwordRequirements = document.querySelector('.password-requirements');

if (passwordInput) {
    passwordInput.addEventListener('input', validatePasswordStrength);
    if (confirmPasswordInput) {
        confirmPasswordInput.addEventListener('input', checkPasswordMatch);
    }
}

function validatePasswordStrength() {
    const password = passwordInput.value;
    const requirements = {
        minLength: password.length >= 8,
        hasUppercase: /[A-Z]/.test(password),
        hasSymbol: /[!@#$%^&*()_+\-=\[\]{};:'",.<>?/\\|`~]/.test(password)
    };

    if (passwordRequirements) {
        updateRequirementUI('minLength', requirements.minLength, 'At least 8 characters');
        updateRequirementUI('hasUppercase', requirements.hasUppercase, 'At least one uppercase letter');
        updateRequirementUI('hasSymbol', requirements.hasSymbol, 'At least one special character');
    }

    return requirements;
}

function updateRequirementUI(id, isMet, text) {
    let element = document.getElementById(`req-${id}`);
    
    if (!element) {
        element = document.createElement('div');
        element.id = `req-${id}`;
        element.className = `requirement ${isMet ? 'met' : 'unmet'}`;
        element.textContent = text;
        
        if (passwordRequirements) {
            passwordRequirements.appendChild(element);
        }
    }

    element.className = `requirement ${isMet ? 'met' : 'unmet'}`;
}

function checkPasswordMatch() {
    if (!confirmPasswordInput || !passwordInput) return;

    const match = passwordInput.value === confirmPasswordInput.value && passwordInput.value.length > 0;
    const matchIndicator = document.getElementById('password-match');

    if (!matchIndicator && match) {
        const indicator = document.createElement('div');
        indicator.id = 'password-match';
        indicator.style.color = '#51cf66';
        indicator.textContent = '✓ Passwords match';
        indicator.style.fontSize = '12px';
        indicator.style.marginTop = '5px';
        confirmPasswordInput.parentElement.appendChild(indicator);
    } else if (matchIndicator && !match) {
        matchIndicator.remove();
    }
}

// ==================== FORM VALIDATION ====================

function validateLoginForm() {
    const email = document.getElementById('email')?.value.trim();
    const password = document.getElementById('password')?.value.trim();

    if (!email || !password) {
        showAlert('error', 'Please fill in all fields');
        return false;
    }

    if (!isValidEmail(email)) {
        showAlert('error', 'Please enter a valid email address');
        return false;
    }

    return true;
}

function validateRegisterForm() {
    const username = document.getElementById('username')?.value.trim();
    const email = document.getElementById('email')?.value.trim();
    const password = document.getElementById('password')?.value;
    const confirmPassword = document.getElementById('confirm_password')?.value;

    if (!username || !email || !password || !confirmPassword) {
        showAlert('error', 'Please fill in all fields');
        return false;
    }

    if (username.length < 3) {
        showAlert('error', 'Username must be at least 3 characters');
        return false;
    }

    if (!isValidEmail(email)) {
        showAlert('error', 'Please enter a valid email address');
        return false;
    }

    if (password !== confirmPassword) {
        showAlert('error', 'Passwords do not match');
        return false;
    }

    const requirements = validatePasswordStrength();
    if (!requirements.minLength || !requirements.hasUppercase || !requirements.hasSymbol) {
        showAlert('error', 'Password does not meet the requirements');
        return false;
    }

    return true;
}

function validateForgotPasswordForm() {
    const email = document.getElementById('email')?.value.trim();

    if (!email) {
        showAlert('error', 'Please enter your email address');
        return false;
    }

    if (!isValidEmail(email)) {
        showAlert('error', 'Please enter a valid email address');
        return false;
    }

    return true;
}

function validateResetPasswordForm() {
    const password = document.getElementById('password')?.value;
    const confirmPassword = document.getElementById('confirm_password')?.value;

    if (!password || !confirmPassword) {
        showAlert('error', 'Please fill in all fields');
        return false;
    }

    if (password !== confirmPassword) {
        showAlert('error', 'Passwords do not match');
        return false;
    }

    const requirements = validatePasswordStrength();
    if (!requirements.minLength || !requirements.hasUppercase || !requirements.hasSymbol) {
        showAlert('error', 'Password does not meet the requirements');
        return false;
    }

    return true;
}

// ==================== UTILITY FUNCTIONS ====================

function isValidEmail(email) {
    const pattern = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/;
    return pattern.test(email);
}

function showAlert(type, message) {
    // Alert will be shown via Flask flash messages
    console.log(`[${type.toUpperCase()}] ${message}`);
}

// ==================== FORM SUBMISSION ====================

document.addEventListener('DOMContentLoaded', function() {
    const forms = document.querySelectorAll('form');

    forms.forEach(form => {
        const formAction = form.getAttribute('action') || form.getAttribute('id');

        form.addEventListener('submit', function(e) {
            if (formAction.includes('login')) {
                if (!validateLoginForm()) {
                    e.preventDefault();
                }
            } else if (formAction.includes('register')) {
                if (!validateRegisterForm()) {
                    e.preventDefault();
                }
            } else if (formAction.includes('forgot')) {
                if (!validateForgotPasswordForm()) {
                    e.preventDefault();
                }
            } else if (formAction.includes('reset')) {
                if (!validateResetPasswordForm()) {
                    e.preventDefault();
                }
            }
        });
    });
});

// ==================== ALERTS AUTO-DISMISS ====================

window.addEventListener('load', function() {
    const alerts = document.querySelectorAll('.alert');
    
    alerts.forEach(alert => {
        // Auto-dismiss non-error alerts after 5 seconds
        if (!alert.classList.contains('alert-error')) {
            setTimeout(() => {
                alert.style.animation = 'slideOut 0.3s ease-out';
                setTimeout(() => {
                    alert.remove();
                }, 300);
            }, 5000);
        }
    });
});

// Add slide-out animation
const style = document.createElement('style');
style.textContent = `
    @keyframes slideOut {
        from {
            opacity: 1;
            transform: translateY(0);
        }
        to {
            opacity: 0;
            transform: translateY(-10px);
        }
    }
`;
document.head.appendChild(style);

// ==================== PASSWORD VISIBILITY TOGGLE ====================

function togglePasswordVisibility(inputId) {
    const input = document.getElementById(inputId);
    const button = event.target;

    if (input.type === 'password') {
        input.type = 'text';
        button.textContent = '👁️‍🗨️ Hide';
    } else {
        input.type = 'password';
        button.textContent = '👁️ Show';
    }
}