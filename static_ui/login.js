let loading = false;

// Check if user is already logged in or returning from OAuth
window.addEventListener('DOMContentLoaded', async () => {
    const urlParams = new URLSearchParams(window.location.search);
    const token = urlParams.get('token');
    
    if (token) {
        // User returned from OAuth, fetch user info
        try {
            const response = await fetch(`/auth/user?token=${token}`);
            const userData = await response.json();
            localStorage.setItem('user', JSON.stringify(userData));
            localStorage.setItem('token', token);
            // Clean URL and redirect
            window.history.replaceState({}, document.title, '/');
            window.location.href = '/';
        } catch (error) {
            console.error('Failed to fetch user info:', error);
        }
        return;
    }
    
    const existingToken = localStorage.getItem('token');
    if (existingToken) {
        window.location.href = '/';
    }
});

async function handleGoogleLogin() {
    if (loading) return;
    
    loading = true;
    const btn = document.getElementById('googleLoginBtn');
    const btnText = document.getElementById('btnText');
    
    btn.disabled = true;
    btnText.innerHTML = '<div class="loading-spinner"></div>';
    
    try {
        const response = await fetch('/auth/login');
        const data = await response.json();
        window.location.href = data.auth_url;
    } catch (error) {
        console.error('Login failed:', error);
        alert('Login failed. Please try again.');
        loading = false;
        btn.disabled = false;
        btnText.textContent = 'Continue with Google';
    }
}

document.getElementById('googleLoginBtn').addEventListener('click', handleGoogleLogin);
