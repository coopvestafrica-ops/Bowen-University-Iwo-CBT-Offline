// Bowen University CBT System - JavaScript Functions

document.addEventListener('DOMContentLoaded', function() {
    // Auto-dismiss flash messages after 5 seconds
    const flashMessages = document.querySelectorAll('.alert');
    flashMessages.forEach(function(message) {
        setTimeout(function() {
            const bsAlert = new bootstrap.Alert(message);
            bsAlert.close();
        }, 5000);
    });

    // Add confirmation to delete actions
    const deleteButtons = document.querySelectorAll('[data-confirm]');
    deleteButtons.forEach(function(button) {
        button.addEventListener('click', function(e) {
            if (!confirm(this.dataset.confirm || 'Are you sure?')) {
                e.preventDefault();
            }
        });
    });

    // Form validation enhancement
    const forms = document.querySelectorAll('form[data-validate]');
    forms.forEach(function(form) {
        form.addEventListener('submit', function(e) {
            if (!form.checkValidity()) {
                e.preventDefault();
                e.stopPropagation();
            }
            form.classList.add('was-validated');
        });
    });
});

// Confirmation helper
function confirmAction(message) {
    return confirm(message || 'Are you sure you want to perform this action?');
}

// Format time helper
function formatTime(seconds) {
    const minutes = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${minutes}:${secs < 10 ? '0' : ''}${secs}`;
}

// Keyboard shortcuts for exam navigation
document.addEventListener('keydown', function(e) {
    // Only activate during exam
    if (document.querySelector('.exam-container')) {
        if (e.key === 'ArrowRight' || e.key === 'n') {
            // Next question
            const nextBtn = document.querySelector('.card-footer .btn-primary');
            if (nextBtn) nextBtn.click();
        } else if (e.key === 'ArrowLeft' || e.key === 'p') {
            // Previous question
            const prevBtn = document.querySelector('.card-footer .btn-secondary');
            if (prevBtn) prevBtn.click();
        } else if (e.key >= '1' && e.key <= '4') {
            // Select option A, B, C, D
            const options = document.querySelectorAll('.option-item input[type="radio"]');
            const optionMap = { '1': 'A', '2': 'B', '3': 'C', '4': 'D' };
            options.forEach(opt => {
                if (opt.value === optionMap[e.key]) {
                    opt.checked = true;
                    opt.dispatchEvent(new Event('change'));
                }
            });
        }
    }
});
