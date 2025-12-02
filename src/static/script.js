// Global variables
let currentUser = null;
let sessionToken = null;
let packages = [];

// API Base URL
const API_BASE = '/api';

// DOM Elements
const elements = {
    navToggle: document.getElementById('nav-toggle'),
    navMenu: document.getElementById('nav-menu'),
    loginBtn: document.getElementById('login-btn'),
    registerBtn: document.getElementById('register-btn'),
    heroStartBtn: document.getElementById('hero-start-btn'),
    heroLearnBtn: document.getElementById('hero-learn-btn'),
    packagesGrid: document.getElementById('packages-grid'),
    loginModal: document.getElementById('login-modal'),
    registerModal: document.getElementById('register-modal'),
    paymentModal: document.getElementById('payment-modal'),
    membersModal: document.getElementById('members-modal'),
    loginForm: document.getElementById('login-form'),
    registerForm: document.getElementById('register-form'),
    contactForm: document.getElementById('contact-form'),
    switchToRegister: document.getElementById('switch-to-register'),
    switchToLogin: document.getElementById('switch-to-login'),
    loadingOverlay: document.getElementById('loading-overlay'),
    toastContainer: document.getElementById('toast-container')
};

// Initialize app
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

function initializeApp() {
    setupEventListeners();
    checkAuthStatus();
    loadPackages();
    setupSmoothScrolling();
}

function setupEventListeners() {
    // Navigation toggle
    if (elements.navToggle) {
        elements.navToggle.addEventListener('click', toggleMobileMenu);
    }

    // Auth buttons
    if (elements.loginBtn) {
        elements.loginBtn.addEventListener('click', () => openModal('login-modal'));
    }
    if (elements.registerBtn) {
        elements.registerBtn.addEventListener('click', () => openModal('register-modal'));
    }

    // Hero buttons
    if (elements.heroStartBtn) {
        elements.heroStartBtn.addEventListener('click', () => {
            if (currentUser) {
                openModal('members-modal');
                loadMembersArea();
            } else {
                openModal('register-modal');
            }
        });
    }

    if (elements.heroLearnBtn) {
        elements.heroLearnBtn.addEventListener('click', () => {
            document.getElementById('packages').scrollIntoView({ behavior: 'smooth' });
        });
    }

    // Forms
    if (elements.loginForm) {
        elements.loginForm.addEventListener('submit', handleLogin);
    }
    if (elements.registerForm) {
        elements.registerForm.addEventListener('submit', handleRegister);
    }
    if (elements.contactForm) {
        elements.contactForm.addEventListener('submit', handleContactForm);
    }

    // Modal switches
    if (elements.switchToRegister) {
        elements.switchToRegister.addEventListener('click', (e) => {
            e.preventDefault();
            closeModal('login-modal');
            openModal('register-modal');
        });
    }
    if (elements.switchToLogin) {
        elements.switchToLogin.addEventListener('click', (e) => {
            e.preventDefault();
            closeModal('register-modal');
            openModal('login-modal');
        });
    }

    // Close modals
    document.querySelectorAll('.close').forEach(closeBtn => {
        closeBtn.addEventListener('click', (e) => {
            const modalId = e.target.getAttribute('data-modal');
            closeModal(modalId);
        });
    });

    // Close modal on outside click
    window.addEventListener('click', (e) => {
        if (e.target.classList.contains('modal')) {
            e.target.style.display = 'none';
        }
    });
}

function toggleMobileMenu() {
    elements.navMenu.classList.toggle('active');
}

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

// Authentication functions
function checkAuthStatus() {
    sessionToken = localStorage.getItem('sessionToken');
    if (sessionToken) {
        fetchUserProfile();
    }
}

async function fetchUserProfile() {
    try {
        const response = await fetch(`${API_BASE}/auth/profile`, {
            headers: {
                'Authorization': `Bearer ${sessionToken}`
            }
        });

        if (response.ok) {
            currentUser = await response.json();
            updateUIForLoggedInUser();
        } else {
            // Invalid session, clear storage
            localStorage.removeItem('sessionToken');
            sessionToken = null;
        }
    } catch (error) {
        console.error('Error fetching user profile:', error);
    }
}

function updateUIForLoggedInUser() {
    if (currentUser) {
        // Update navigation
        elements.loginBtn.textContent = currentUser.username;
        elements.loginBtn.onclick = () => openModal('members-modal');
        elements.registerBtn.textContent = 'Logout';
        elements.registerBtn.onclick = handleLogout;

        // Update hero button
        elements.heroStartBtn.textContent = 'My Dashboard';
    }
}

async function handleLogin(e) {
    e.preventDefault();
    showLoading(true);

    const formData = new FormData(e.target);
    const loginData = {
        username: formData.get('username'),
        password: formData.get('password')
    };

    try {
        const response = await fetch(`${API_BASE}/auth/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(loginData)
        });

        const result = await response.json();

        if (response.ok) {
            sessionToken = result.session_token;
            currentUser = result.user;
            localStorage.setItem('sessionToken', sessionToken);
            
            closeModal('login-modal');
            updateUIForLoggedInUser();
            showToast('Login successful!', 'success');
            
            // Load members area if needed
            loadMembersArea();
        } else {
            showToast(result.error || 'Login failed', 'error');
        }
    } catch (error) {
        showToast('Network error. Please try again.', 'error');
    } finally {
        showLoading(false);
    }
}

async function handleRegister(e) {
    e.preventDefault();
    showLoading(true);

    const formData = new FormData(e.target);
    const registerData = {
        username: formData.get('username'),
        email: formData.get('email'),
        password: formData.get('password'),
        first_name: formData.get('first_name'),
        last_name: formData.get('last_name'),
        phone: formData.get('phone')
    };

    try {
        const response = await fetch(`${API_BASE}/auth/register`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(registerData)
        });

        const result = await response.json();

        if (response.ok) {
            closeModal('register-modal');
            showToast('Registration successful! Please login.', 'success');
            openModal('login-modal');
        } else {
            showToast(result.error || 'Registration failed', 'error');
        }
    } catch (error) {
        showToast('Network error. Please try again.', 'error');
    } finally {
        showLoading(false);
    }
}

async function handleLogout() {
    try {
        if (sessionToken) {
            await fetch(`${API_BASE}/auth/logout`, {
                method: 'POST',
                headers: {
                    'Authorization': `Bearer ${sessionToken}`
                }
            });
        }
    } catch (error) {
        console.error('Logout error:', error);
    } finally {
        // Clear local data
        localStorage.removeItem('sessionToken');
        sessionToken = null;
        currentUser = null;
        
        // Reset UI
        elements.loginBtn.textContent = 'Login';
        elements.loginBtn.onclick = () => openModal('login-modal');
        elements.registerBtn.textContent = 'Get Started';
        elements.registerBtn.onclick = () => openModal('register-modal');
        elements.heroStartBtn.textContent = 'Start Your Journey';
        
        showToast('Logged out successfully', 'success');
        closeModal('members-modal');
    }
}

// Package functions
async function loadPackages() {
    try {
        const response = await fetch(`${API_BASE}/packages/`);
        if (response.ok) {
            packages = await response.json();
            renderPackages();
        }
    } catch (error) {
        console.error('Error loading packages:', error);
    }
}

function renderPackages() {
    if (!elements.packagesGrid) return;

    elements.packagesGrid.innerHTML = packages.map(pkg => `
        <div class="package-card ${pkg.access_level === 'pro' ? 'featured' : ''}">
            <div class="package-header">
                <div class="package-type">${pkg.content_type}</div>
                <h3 class="package-name">${pkg.name}</h3>
                <div class="package-price">
                    $${pkg.price_usd}
                    <span class="package-currency">USD</span>
                </div>
                <div class="package-price">
                    ${pkg.price_usdt}
                    <span class="package-currency">USDT</span>
                </div>
            </div>
            <p class="package-description">${pkg.description}</p>
            <ul class="package-features">
                ${getPackageFeatures(pkg).map(feature => `
                    <li><i class="fas fa-check"></i> ${feature}</li>
                `).join('')}
            </ul>
            <div class="package-actions">
                <button class="btn-primary" onclick="purchasePackage(${pkg.id})">
                    Purchase Now
                </button>
                <button class="btn-secondary" onclick="viewPackageDetails(${pkg.id})">
                    Learn More
                </button>
            </div>
        </div>
    `).join('');
}

function getPackageFeatures(pkg) {
    const baseFeatures = [
        `${pkg.duration_days} days access`,
        'Mobile friendly',
        '24/7 support'
    ];

    switch (pkg.package_type) {
        case 'video':
            return ['HD training videos', 'Exercise demonstrations', ...baseFeatures];
        case 'meal_plan':
            return ['Custom meal plans', 'Nutrition guidance', 'Recipe collection', ...baseFeatures];
        case 'one_on_one':
            return ['Personal trainer', 'Video call sessions', 'Custom workout plan', ...baseFeatures];
        case 'combo':
            return ['All training videos', 'Custom meal plans', '1-on-1 sessions', 'Priority support', ...baseFeatures];
        default:
            return baseFeatures;
    }
}

async function purchasePackage(packageId) {
    if (!currentUser) {
        showToast('Please login to purchase packages', 'warning');
        openModal('login-modal');
        return;
    }

    const pkg = packages.find(p => p.id === packageId);
    if (!pkg) return;

    // Open payment modal
    openModal('payment-modal');
    renderPaymentForm(pkg);
}

function renderPaymentForm(pkg) {
    const paymentContent = document.getElementById('payment-content');
    paymentContent.innerHTML = `
        <div class="payment-package-info">
            <h3>${pkg.name}</h3>
            <p>${pkg.description}</p>
            <div class="package-price">
                <strong>Price: $${pkg.price_usd} USD / ${pkg.price_usdt} USDT</strong>
            </div>
        </div>
        
        <div class="payment-methods">
            <div class="payment-method" data-method="tron">
                <i class="fab fa-bitcoin"></i>
                <h4>TRON (USDT)</h4>
                <p>Pay with USDT-TRC20</p>
            </div>
            <div class="payment-method" data-method="paypal">
                <i class="fab fa-paypal"></i>
                <h4>PayPal</h4>
                <p>Pay with PayPal</p>
            </div>
        </div>
        
        <div id="payment-details" class="payment-details" style="display: none;">
            <!-- Payment details will be loaded here -->
        </div>
    `;

    // Add payment method selection
    document.querySelectorAll('.payment-method').forEach(method => {
        method.addEventListener('click', () => {
            document.querySelectorAll('.payment-method').forEach(m => m.classList.remove('active'));
            method.classList.add('active');
            
            const paymentMethod = method.getAttribute('data-method');
            initiatePayment(pkg.id, paymentMethod);
        });
    });
}

async function initiatePayment(packageId, paymentMethod) {
    showLoading(true);

    try {
        const response = await fetch(`${API_BASE}/payment/initiate`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${sessionToken}`
            },
            body: JSON.stringify({
                package_id: packageId,
                payment_method: paymentMethod
            })
        });

        const result = await response.json();

        if (response.ok) {
            renderPaymentDetails(result, paymentMethod);
        } else {
            showToast(result.error || 'Failed to initiate payment', 'error');
        }
    } catch (error) {
        showToast('Network error. Please try again.', 'error');
    } finally {
        showLoading(false);
    }
}

function renderPaymentDetails(paymentData, paymentMethod) {
    const paymentDetails = document.getElementById('payment-details');
    paymentDetails.style.display = 'block';

    if (paymentMethod === 'tron') {
        paymentDetails.innerHTML = `
            <h4>TRON USDT Payment</h4>
            <p>Send exactly <strong>${paymentData.amount} USDT</strong> to the following wallet address:</p>
            <div class="wallet-address">
                ${paymentData.wallet_address}
            </div>
            <button class="btn-secondary" onclick="copyToClipboard('${paymentData.wallet_address}')">
                <i class="fas fa-copy"></i> Copy Address
            </button>
            
            <div class="form-group">
                <label for="tx-hash">Transaction Hash</label>
                <input type="text" id="tx-hash" placeholder="Enter transaction hash after payment">
            </div>
            
            <button class="btn-primary" onclick="verifyTronPayment(${paymentData.payment_id})">
                Verify Payment
            </button>
            
            <div class="payment-instructions">
                <h5>Instructions:</h5>
                <ol>
                    <li>Copy the wallet address above</li>
                    <li>Send exactly ${paymentData.amount} USDT using TRC20 network</li>
                    <li>Wait for transaction confirmation</li>
                    <li>Enter the transaction hash and click "Verify Payment"</li>
                </ol>
            </div>
        `;
    } else if (paymentMethod === 'paypal') {
        paymentDetails.innerHTML = `
            <h4>PayPal Payment</h4>
            <p>Amount: <strong>$${paymentData.amount} USD</strong></p>
            
            <a href="${paymentData.paypal_payment_url}" target="_blank" class="btn-primary">
                <i class="fab fa-paypal"></i> Pay with PayPal
            </a>
            
            <div class="payment-instructions">
                <h5>Instructions:</h5>
                <ol>
                    <li>Click the "Pay with PayPal" button above</li>
                    <li>Complete the payment on PayPal</li>
                    <li>Return to this page after payment</li>
                    <li>Your access will be granted automatically</li>
                </ol>
            </div>
            
            <button class="btn-secondary" onclick="checkPaymentStatus(${paymentData.payment_id})">
                Check Payment Status
            </button>
        `;
    }
}

async function verifyTronPayment(paymentId) {
    const txHash = document.getElementById('tx-hash').value.trim();
    if (!txHash) {
        showToast('Please enter the transaction hash', 'warning');
        return;
    }

    showLoading(true);

    try {
        const response = await fetch(`${API_BASE}/payment/verify-tron/${paymentId}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${sessionToken}`
            },
            body: JSON.stringify({
                transaction_hash: txHash
            })
        });

        const result = await response.json();

        if (response.ok) {
            showToast('Payment verified successfully! Access granted.', 'success');
            closeModal('payment-modal');
            loadMembersArea();
            openModal('members-modal');
        } else {
            showToast(result.error || 'Payment verification failed', 'error');
        }
    } catch (error) {
        showToast('Network error. Please try again.', 'error');
    } finally {
        showLoading(false);
    }
}

async function checkPaymentStatus(paymentId) {
    showLoading(true);

    try {
        const response = await fetch(`${API_BASE}/payment/status/${paymentId}`, {
            headers: {
                'Authorization': `Bearer ${sessionToken}`
            }
        });

        const result = await response.json();

        if (response.ok) {
            if (result.status === 'completed') {
                showToast('Payment completed! Access granted.', 'success');
                closeModal('payment-modal');
                loadMembersArea();
                openModal('members-modal');
            } else {
                showToast(`Payment status: ${result.status}`, 'warning');
            }
        } else {
            showToast('Failed to check payment status', 'error');
        }
    } catch (error) {
        showToast('Network error. Please try again.', 'error');
    } finally {
        showLoading(false);
    }
}

// Members area functions
async function loadMembersArea() {
    if (!currentUser) return;

    const membersContent = document.getElementById('members-content');
    membersContent.innerHTML = `
        <div class="members-nav">
            <button class="active" onclick="showMembersTab('packages')">My Packages</button>
            <button onclick="showMembersTab('profile')">Profile</button>
            <button onclick="showMembersTab('payments')">Payment History</button>
        </div>
        <div id="members-tab-content">
            <!-- Tab content will be loaded here -->
        </div>
    `;

    showMembersTab('packages');
}

async function showMembersTab(tab) {
    // Update nav
    document.querySelectorAll('.members-nav button').forEach(btn => {
        btn.classList.remove('active');
    });
    event.target.classList.add('active');

    const tabContent = document.getElementById('members-tab-content');
    showLoading(true);

    try {
        switch (tab) {
            case 'packages':
                await loadUserPackages(tabContent);
                break;
            case 'profile':
                await loadUserProfile(tabContent);
                break;
            case 'payments':
                await loadPaymentHistory(tabContent);
                break;
        }
    } catch (error) {
        tabContent.innerHTML = '<p>Error loading content. Please try again.</p>';
    } finally {
        showLoading(false);
    }
}

async function loadUserPackages(container) {
    const response = await fetch(`${API_BASE}/packages/my-packages`, {
        headers: {
            'Authorization': `Bearer ${sessionToken}`
        }
    });

    if (response.ok) {
        const userPackages = await response.json();
        
        if (userPackages.length === 0) {
            container.innerHTML = `
                <div class="text-center">
                    <h3>No packages yet</h3>
                    <p>You haven't purchased any packages yet. Browse our available packages to get started!</p>
                    <button class="btn-primary" onclick="closeModal('members-modal'); document.getElementById('packages').scrollIntoView({behavior: 'smooth'})">
                        Browse Packages
                    </button>
                </div>
            `;
        } else {
            container.innerHTML = `
                <h3>My Training Packages</h3>
                ${userPackages.map(pkg => `
                    <div class="package-access">
                        <div class="access-header">
                            <h4>${pkg.name}</h4>
                            <span class="access-status active">Active</span>
                        </div>
                        <p>${pkg.description}</p>
                        <div class="package-actions">
                            <button class="btn-primary" onclick="accessPackageContent(${pkg.id})">
                                Access Content
                            </button>
                        </div>
                    </div>
                `).join('')}
            `;
        }
    }
}

async function accessPackageContent(packageId) {
    showLoading(true);

    try {
        const response = await fetch(`${API_BASE}/packages/content/${packageId}`, {
            headers: {
                'Authorization': `Bearer ${sessionToken}`
            }
        });

        const result = await response.json();

        if (response.ok) {
            displayPackageContent(result);
        } else {
            showToast(result.error || 'Failed to access content', 'error');
        }
    } catch (error) {
        showToast('Network error. Please try again.', 'error');
    } finally {
        showLoading(false);
    }
}

function displayPackageContent(contentData) {
    const tabContent = document.getElementById('members-tab-content');
    
    let contentHtml = `
        <div class="package-content">
            <h3>${contentData.package.name}</h3>
            <p>${contentData.package.description}</p>
    `;

    switch (contentData.content_type) {
        case 'video':
            contentHtml += `
                <div class="content-section">
                    <h4>Training Videos</h4>
                    ${contentData.video_url ? `
                        <div class="video-container">
                            <a href="${contentData.video_url}" target="_blank" class="btn-primary">
                                <i class="fas fa-play"></i> Watch Videos
                            </a>
                        </div>
                    ` : '<p>Video content will be available soon.</p>'}
                </div>
            `;
            break;
        case 'meal_plan':
            contentHtml += `
                <div class="content-section">
                    <h4>Meal Plan</h4>
                    ${contentData.download_url ? `
                        <a href="${contentData.download_url}" target="_blank" class="btn-primary">
                            <i class="fas fa-download"></i> Download Meal Plan
                        </a>
                    ` : '<p>Meal plan will be available soon.</p>'}
                </div>
            `;
            break;
        case 'one_on_one':
            contentHtml += `
                <div class="content-section">
                    <h4>1-on-1 Coaching</h4>
                    ${contentData.zoom_link ? `
                        <a href="${contentData.zoom_link}" target="_blank" class="btn-primary">
                            <i class="fas fa-video"></i> Join Session
                        </a>
                        <p class="mt-2">${contentData.booking_instructions}</p>
                    ` : '<p>Session link will be provided soon.</p>'}
                </div>
            `;
            break;
        case 'combo':
            contentHtml += `
                <div class="content-section">
                    <h4>Complete Package Access</h4>
                    ${contentData.video_url ? `
                        <a href="${contentData.video_url}" target="_blank" class="btn-primary mb-2">
                            <i class="fas fa-play"></i> Training Videos
                        </a>
                    ` : ''}
                    ${contentData.zoom_link ? `
                        <a href="${contentData.zoom_link}" target="_blank" class="btn-primary mb-2">
                            <i class="fas fa-video"></i> 1-on-1 Sessions
                        </a>
                    ` : ''}
                    <p>${contentData.additional_resources}</p>
                </div>
            `;
            break;
    }

    contentHtml += `
            <button class="btn-secondary" onclick="showMembersTab('packages')">
                <i class="fas fa-arrow-left"></i> Back to Packages
            </button>
        </div>
    `;

    tabContent.innerHTML = contentHtml;
}

async function loadUserProfile(container) {
    container.innerHTML = `
        <h3>Profile Information</h3>
        <div class="profile-info">
            <p><strong>Username:</strong> ${currentUser.username}</p>
            <p><strong>Email:</strong> ${currentUser.email}</p>
            <p><strong>Name:</strong> ${currentUser.first_name} ${currentUser.last_name}</p>
            <p><strong>Access Level:</strong> ${currentUser.access_level}</p>
            <p><strong>Member Since:</strong> ${new Date(currentUser.created_at).toLocaleDateString()}</p>
        </div>
        
        <button class="btn-primary" onclick="editProfile()">Edit Profile</button>
    `;
}

async function loadPaymentHistory(container) {
    const response = await fetch(`${API_BASE}/payment/history`, {
        headers: {
            'Authorization': `Bearer ${sessionToken}`
        }
    });

    if (response.ok) {
        const payments = await response.json();
        
        if (payments.length === 0) {
            container.innerHTML = `
                <h3>Payment History</h3>
                <p>No payments found.</p>
            `;
        } else {
            container.innerHTML = `
                <h3>Payment History</h3>
                <div class="payment-history">
                    ${payments.map(payment => `
                        <div class="payment-record">
                            <div class="payment-header">
                                <span class="payment-method">${payment.payment_method.toUpperCase()}</span>
                                <span class="payment-status ${payment.status}">${payment.status}</span>
                            </div>
                            <p><strong>Amount:</strong> ${payment.amount} ${payment.currency}</p>
                            <p><strong>Date:</strong> ${new Date(payment.created_at).toLocaleDateString()}</p>
                            <p><strong>Transaction ID:</strong> ${payment.transaction_id}</p>
                        </div>
                    `).join('')}
                </div>
            `;
        }
    }
}

// Utility functions
function openModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.style.display = 'block';
        document.body.style.overflow = 'hidden';
    }
}

function closeModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.style.display = 'none';
        document.body.style.overflow = 'auto';
    }
}

function showLoading(show) {
    elements.loadingOverlay.style.display = show ? 'flex' : 'none';
}

function showToast(message, type = 'success') {
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.innerHTML = `
        <div class="toast-content">
            <p>${message}</p>
        </div>
    `;

    elements.toastContainer.appendChild(toast);

    // Auto remove after 5 seconds
    setTimeout(() => {
        toast.remove();
    }, 5000);

    // Remove on click
    toast.addEventListener('click', () => {
        toast.remove();
    });
}

function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        showToast('Address copied to clipboard!', 'success');
    }).catch(() => {
        showToast('Failed to copy address', 'error');
    });
}

async function handleContactForm(e) {
    e.preventDefault();
    showToast('Message sent! We will get back to you soon.', 'success');
    e.target.reset();
}

function viewPackageDetails(packageId) {
    const pkg = packages.find(p => p.id === packageId);
    if (!pkg) return;

    showToast(`${pkg.name}: ${pkg.description}`, 'info');
}

// Scroll effects
window.addEventListener('scroll', () => {
    const navbar = document.querySelector('.navbar');
    if (window.scrollY > 100) {
        navbar.style.background = 'rgba(255, 255, 255, 0.98)';
    } else {
        navbar.style.background = 'rgba(255, 255, 255, 0.95)';
    }
});

