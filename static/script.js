// Common utility functions

function showMessage(message, type = 'success') {
    const messageDiv = document.getElementById('message');
    messageDiv.textContent = message;
    messageDiv.className = type;
    messageDiv.style.display = 'block';
    
    setTimeout(() => {
        messageDiv.style.display = 'none';
    }, 5000);
}

function formatDate(dateString) {
    if (!dateString) return 'N/A';
    const date = new Date(dateString);
    return date.toLocaleString();
}

function formatCurrency(amount) {
    return `₹${parseFloat(amount).toFixed(2)}`;
}

// Add event listeners for common functionality
document.addEventListener('DOMContentLoaded', function() {
    console.log('TPAP Loyalty System Demo Loaded');
});