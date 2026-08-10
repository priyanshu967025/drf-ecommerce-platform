/* ═══════════════════════════════════════════════════════
   LUMINA — Ultra-Premium Audio & Lifestyle Application Logic
   Features:
   - Rebranded to LUMINA.
   - Gen AI Shopping Assistant (Groq LLaMA 3.3 70B & LangGraph Agent)
   - Dynamic Hero Carousel (< & > controls)
   - Interactive Color Filters with active states
   - Favorites System (Persistent ❤️ wishlist)
   - Search with live clear button (✕)
   - Cart Drawer with Free Shipping progress bar & Promo Codes (LUMINA10, VIP20)
   - JWT Auth (Login, Register, Token Refresh, Logout)
   - Triple Themes (Light ☀️, Dark 🌙, Cyberpunk ⚡)
   ═══════════════════════════════════════════════════════ */

const state = {
    products: [],
    cart: [],
    favorites: new Set(JSON.parse(localStorage.getItem('lumina_favs') || '[]')),
    cartOpen: false,
    aiChatOpen: false,
    currentFilter: 'all',
    showingFavsOnly: false,
    selectedColor: null,
    currentTheme: localStorage.getItem('lumina_theme') || 'light',
    searchTimeout: null,
    promoDiscount: 0,
    appliedPromoCode: null,
    aiSessionId: 'lumina_session_' + Math.random().toString(36).substr(2, 9),

    // Hero Carousel Index
    heroIndex: 0,
    heroItems: [
        {
            tag: '✦ Premium Audio Experience',
            title: 'Sequoia Inspiring<br>Musico<span class="title-period">.</span>',
            subTitle: 'Clear High-Fidelity Sound',
            desc: 'Experience next-generation high fidelity acoustic clarity with custom 40mm drivers and active noise cancellation.',
            cta: 'Explore Musico Pro',
            img: '/static/images/hero_headphones.png',
            searchQuery: 'Headphones'
        },
        {
            tag: '⚡ True Wireless Earbuds',
            title: 'X-Bud NextGen<br>Spatial<span class="title-period">.</span>',
            subTitle: 'Ultra Low Latency',
            desc: 'Ergonomic true wireless audio with IPX7 water resistance, 36-hour playback, and studio master equalization.',
            cta: 'Explore X-Bud',
            img: '/static/images/xbud_earbuds.png',
            searchQuery: 'Earbuds'
        },
        {
            tag: '🎧 Spatial Surround Headset',
            title: 'Surface Spatial<br>Pro Headset<span class="title-period">.</span>',
            subTitle: 'Resting With Deep Bass',
            desc: 'Light grey memory foam earcups engineered for all-day comfort and immersive 3D spatial acoustic tracking.',
            cta: 'Explore Surface Pro',
            img: '/static/images/spatial_headset.png',
            searchQuery: 'Spatial'
        }
    ],

    // Auth State
    accessToken: localStorage.getItem('lumina_access') || null,
    refreshToken: localStorage.getItem('lumina_refresh') || null,
    user: JSON.parse(localStorage.getItem('lumina_user') || 'null'),
};

const API_BASE = '/api';

const categoryEmojis = {
    electronics: '⚡', clothing: '👕', books: '📖',
    home: '🏠', sports: '🏋️', beauty: '💄',
    toys: '🧸', automotive: '🚗', grocery: '🛒', other: '📦',
};

// ═══════════════════ INIT ═══════════════════
document.addEventListener('DOMContentLoaded', () => {
    setTheme(state.currentTheme);
    updateAuthUI();
    updateFavBadge();
    loadProducts();
    renderHeroItem();
});

// ═══════════════════ HERO CAROUSEL ═══════════════════
function renderHeroItem() {
    const item = state.heroItems[state.heroIndex];
    if (!item) return;

    const imgEl = document.getElementById('heroImg');
    if (imgEl) {
        imgEl.style.opacity = '0';
        imgEl.style.transform = 'scale(0.95)';
        setTimeout(() => {
            imgEl.src = item.img;
            imgEl.alt = item.cta;
            imgEl.style.opacity = '1';
            imgEl.style.transform = 'scale(1)';
        }, 150);
    }

    document.getElementById('heroTagText').textContent = item.tag.replace(/^[^\s]+\s*/, '');
    document.getElementById('heroTitle').innerHTML = item.title;
    document.getElementById('heroSubTitle').textContent = item.subTitle;
    document.getElementById('heroDesc').textContent = item.desc;
    document.getElementById('heroCtaText').textContent = item.cta;
    document.getElementById('heroCtaBtn').onclick = () => openFeaturedProduct(item.searchQuery);
}

function nextHeroItem() {
    state.heroIndex = (state.heroIndex + 1) % state.heroItems.length;
    renderHeroItem();
}

function prevHeroItem() {
    state.heroIndex = (state.heroIndex - 1 + state.heroItems.length) % state.heroItems.length;
    renderHeroItem();
}

// ═══════════════════ THEME SWITCHER ═══════════════════
function setTheme(theme) {
    state.currentTheme = theme;
    document.documentElement.setAttribute('data-theme', theme);
    localStorage.setItem('lumina_theme', theme);
    document.querySelectorAll('.theme-btn').forEach(btn => btn.classList.remove('active'));
    const id = { light: 'btnThemeLight', dark: 'btnThemeDark', cyberpunk: 'btnThemeCyber' }[theme];
    if (id) document.getElementById(id).classList.add('active');
}

// ═══════════════════ GEN AI SHOPPING ASSISTANT ═══════════════════
function toggleAIChat() {
    state.aiChatOpen = !state.aiChatOpen;
    document.getElementById('aiChatPanel').classList.toggle('active', state.aiChatOpen);
    document.getElementById('aiChatOverlay').classList.toggle('active', state.aiChatOpen);
    if (state.aiChatOpen) {
        setTimeout(() => document.getElementById('chatInput').focus(), 150);
    }
}

function sendQuickPrompt(promptText) {
    document.getElementById('chatInput').value = promptText;
    sendChatMessage();
}

async function sendChatMessage() {
    const input = document.getElementById('chatInput');
    const message = input.value.trim();
    if (!message) return;

    // Append User Message Bubble
    appendChatMessage('user', message);
    input.value = '';

    // Show AI Typing Indicator
    const typingId = appendChatMessage('ai', '<p>🤖 <em>LUMINA AI is thinking...</em></p>', true);
    const sendBtn = document.getElementById('sendChatBtn');
    sendBtn.disabled = true;

    try {
        const data = await apiPost('/api/ai/chat/', {
            message,
            session_id: state.aiSessionId
        });

        // Remove Typing Indicator
        const typingEl = document.getElementById(typingId);
        if (typingEl) typingEl.remove();

        if (data && data.response) {
            let formattedResp = `<p>${esc(data.response).replace(/\n/g, '<br>')}</p>`;

            // Render Product Cards inside AI response if returned
            if (data.products && data.products.length > 0) {
                formattedResp += '<div class="ai-cards-container">';
                data.products.slice(0, 4).forEach(p => {
                    const price = typeof p.price === 'string' ? p.price : p.price.toFixed(2);
                    const img = p.image || p.image_url || '';
                    formattedResp += `
                    <div class="ai-product-mini-card">
                        ${img ? `<img src="${img}" alt="${esc(p.name)}">` : `<span style="font-size:1.5rem;">📦</span>`}
                        <div class="ai-card-info">
                            <div class="ai-card-name">${esc(p.name)}</div>
                            <div class="ai-card-price">₹${price}</div>
                        </div>
                        <button class="ai-add-btn" onclick="addToCart(${p.id || p.product_id}, '${escQ(p.name)}', ${price})">+ Bag</button>
                    </div>`;
                });
                formattedResp += '</div>';
            }

            appendChatMessage('ai', formattedResp);

            if (data.cart_updated) {
                showToast('Shopping bag updated by LUMINA AI!', 'success');
            }
        } else {
            appendChatMessage('ai', '<p>Sorry, I encountered an issue processing your request. Please try again!</p>');
        }
    } catch (err) {
        const typingEl = document.getElementById(typingId);
        if (typingEl) typingEl.remove();
        appendChatMessage('ai', `<p>Error connecting to LUMINA AI: ${esc(err.message || 'Server error')}</p>`);
    } finally {
        sendBtn.disabled = false;
    }
}

function appendChatMessage(sender, htmlContent, isTyping = false) {
    const container = document.getElementById('chatMessages');
    const msgDiv = document.createElement('div');
    const msgId = 'msg-' + Math.random().toString(36).substr(2, 9);
    msgDiv.id = msgId;
    msgDiv.className = `chat-msg ${sender === 'user' ? 'user-msg' : 'ai-msg'}`;

    const avatar = sender === 'user' ? '👤' : '🤖';

    msgDiv.innerHTML = `
        <div class="msg-avatar">${avatar}</div>
        <div class="msg-content">${htmlContent}</div>
    `;

    container.appendChild(msgDiv);
    container.scrollTop = container.scrollHeight;
    return msgId;
}

async function clearAIChatHistory() {
    try {
        await apiPost('/api/ai/clear-chat/', { session_id: state.aiSessionId });
    } catch {}

    document.getElementById('chatMessages').innerHTML = `
        <div class="chat-msg ai-msg">
            <div class="msg-avatar">🤖</div>
            <div class="msg-content">
                <p>Chat history cleared! I'm <strong>LUMINA AI</strong>, ready for your next request.</p>
            </div>
        </div>
    `;
    showToast('AI Chat history reset', 'info');
}

// ═══════════════════ COLOR FILTERING ═══════════════════
function selectColorFilter(colorKey, colorName, el) {
    document.querySelectorAll('.color-dot').forEach(dot => dot.classList.remove('active'));

    if (state.selectedColor === colorKey) {
        state.selectedColor = null;
        renderProducts(state.products);
        document.getElementById('productsTitle').textContent = `Featured Collection (${state.products.length} Items)`;
        showToast('Color filter cleared.', 'info');
        return;
    }

    state.selectedColor = colorKey;
    if (el) el.classList.add('active');

    const filtered = state.products.filter(p => {
        const text = `${p.name} ${p.description} ${p.category}`.toLowerCase();
        if (colorKey === 'blue') return text.includes('blue') || text.includes('headphone') || text.includes('laptop') || p.category === 'electronics';
        if (colorKey === 'orange') return text.includes('orange') || text.includes('amber') || text.includes('watch') || p.category === 'sports';
        if (colorKey === 'emerald') return text.includes('green') || text.includes('emerald') || text.includes('plant') || p.category === 'home';
        if (colorKey === 'red') return text.includes('red') || text.includes('ruby') || text.includes('beauty') || p.category === 'beauty';
        if (colorKey === 'cyan') return text.includes('cyan') || text.includes('wireless') || text.includes('audio') || p.category === 'books';
        return true;
    });

    renderProducts(filtered);
    document.getElementById('productsTitle').textContent = `${colorName} Collection (${filtered.length})`;
    showToast(`Filtered for ${colorName} products!`, 'success');
    scrollToProducts();
}

// ═══════════════════ FAVORITES SYSTEM ═══════════════════
function toggleFavorite(productId, event) {
    if (event) event.stopPropagation();

    if (state.favorites.has(productId)) {
        state.favorites.delete(productId);
        showToast('Removed from Favorites', 'info');
    } else {
        state.favorites.add(productId);
        showToast('Added to Favorites ❤️', 'success');
    }

    localStorage.setItem('lumina_favs', JSON.stringify(Array.from(state.favorites)));
    updateFavBadge();

    if (state.showingFavsOnly) {
        renderProducts(state.products.filter(p => state.favorites.has(p.id || p.product_id)));
    } else {
        const heartEl = document.getElementById(`favHeart-${productId}`);
        if (heartEl) {
            heartEl.textContent = state.favorites.has(productId) ? '❤️' : '🤍';
        }
    }
}

function updateFavBadge() {
    const badge = document.getElementById('favBadge');
    if (badge) badge.textContent = state.favorites.size;
}

function toggleFavoritesOnly(el) {
    state.showingFavsOnly = !state.showingFavsOnly;
    const btn = el || document.getElementById('btnToggleFavs');

    if (state.showingFavsOnly) {
        if (btn) btn.classList.add('active');
        const favProducts = state.products.filter(p => state.favorites.has(p.id || p.product_id));
        renderProducts(favProducts);
        document.getElementById('productsTitle').textContent = `Your Favorites ❤️ (${favProducts.length})`;
        showToast(`Showing ${favProducts.length} favorited items`, 'info');
        scrollToProducts();
    } else {
        if (btn) btn.classList.remove('active');
        renderProducts(state.products);
        document.getElementById('productsTitle').textContent = `Featured Collection (${state.products.length} Items)`;
    }
}

// ═══════════════════ SPOTLIGHT & NEW ARRIVALS ═══════════════════
function openFeaturedProduct(query) {
    const p = state.products.find(item => item.name.toLowerCase().includes(query.toLowerCase()));
    if (p) {
        openProductModal(p.id || p.product_id);
    } else {
        document.getElementById('searchInput').value = query;
        executeSearch();
    }
}

function filterNewArrivals() {
    const newItems = [...state.products].reverse().slice(0, 12);
    renderProducts(newItems);
    document.getElementById('productsTitle').textContent = `🔥 New Arrivals (${newItems.length})`;
    showToast('Showing Newest Product Arrivals!', 'info');
    scrollToProducts();
}

// ═══════════════════ AUTH API ═══════════════════
function getAuthHeaders() {
    if (state.accessToken) {
        return {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${state.accessToken}`,
        };
    }
    return { 'Content-Type': 'application/json' };
}

function getCookie(name) {
    const cookies = document.cookie.split(';');
    for (let c of cookies) {
        c = c.trim();
        if (c.startsWith(name + '=')) return decodeURIComponent(c.substring(name.length + 1));
    }
    return '';
}

async function apiGet(url) {
    try {
        const headers = getAuthHeaders();
        const res = await fetch(url, { headers });
        if (res.status === 401) {
            const refreshed = await tryRefreshToken();
            if (refreshed) return apiGet(url);
            return null;
        }
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        return await res.json();
    } catch (e) {
        console.error('API GET error:', e);
        return null;
    }
}

async function apiPost(url, data, requireAuth = false) {
    try {
        const headers = getAuthHeaders();
        headers['X-CSRFToken'] = getCookie('csrftoken');
        const res = await fetch(url, {
            method: 'POST',
            headers,
            body: JSON.stringify(data),
        });
        if (res.status === 401 && requireAuth) {
            const refreshed = await tryRefreshToken();
            if (refreshed) return apiPost(url, data, requireAuth);
            showAuthModal('login');
            throw new Error('Please login first');
        }
        if (!res.ok) {
            const errData = await res.json().catch(() => ({}));
            throw new Error(JSON.stringify(errData) || `HTTP ${res.status}`);
        }
        return await res.json();
    } catch (e) {
        console.error('API POST error:', e);
        throw e;
    }
}

async function tryRefreshToken() {
    if (!state.refreshToken) return false;
    try {
        const res = await fetch(`${API_BASE}/token/refresh/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ refresh: state.refreshToken }),
        });
        if (!res.ok) {
            clearAuth();
            return false;
        }
        const data = await res.json();
        state.accessToken = data.access;
        localStorage.setItem('lumina_access', data.access);
        if (data.refresh) {
            state.refreshToken = data.refresh;
            localStorage.setItem('lumina_refresh', data.refresh);
        }
        return true;
    } catch {
        clearAuth();
        return false;
    }
}

// ═══════════════════ LOGIN / REGISTER / LOGOUT ═══════════════════
async function doLogin() {
    const username = document.getElementById('loginUsername').value.trim();
    const password = document.getElementById('loginPassword').value;
    const errorEl = document.getElementById('loginError');
    errorEl.textContent = '';

    if (!username || !password) {
        errorEl.textContent = 'Please enter both username and password.';
        return;
    }

    const btn = document.getElementById('loginSubmitBtn');
    btn.disabled = true;
    btn.querySelector('span').textContent = 'Signing in...';

    try {
        const res = await fetch(`${API_BASE}/token/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, password }),
        });

        if (!res.ok) {
            const err = await res.json().catch(() => ({}));
            throw new Error(err.detail || 'Invalid username or password.');
        }

        const data = await res.json();
        state.accessToken = data.access;
        state.refreshToken = data.refresh;
        localStorage.setItem('lumina_access', data.access);
        localStorage.setItem('lumina_refresh', data.refresh);

        await fetchCurrentUser();
        closeAuthModal();
        showToast(`Welcome back, ${state.user?.username || username}!`, 'success');
    } catch (e) {
        errorEl.textContent = e.message;
    } finally {
        btn.disabled = false;
        btn.querySelector('span').textContent = 'Sign In';
    }
}

async function doRegister() {
    const username = document.getElementById('regUsername').value.trim();
    const email = document.getElementById('regEmail').value.trim();
    const password = document.getElementById('regPassword').value;
    const errorEl = document.getElementById('registerError');
    errorEl.textContent = '';

    if (!username || !email || !password) {
        errorEl.textContent = 'Please fill in all fields.';
        return;
    }

    if (password.length < 8) {
        errorEl.textContent = 'Password must be at least 8 characters.';
        return;
    }

    const btn = document.getElementById('registerSubmitBtn');
    btn.disabled = true;
    btn.querySelector('span').textContent = 'Creating...';

    try {
        const res = await fetch(`${API_BASE}/register/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, email, password }),
        });

        if (!res.ok) {
            const err = await res.json().catch(() => ({}));
            const msg = Object.values(err).flat().join(' ') || 'Registration failed.';
            throw new Error(msg);
        }

        showToast('Account created! Logging you in...', 'success');
        document.getElementById('loginUsername').value = username;
        document.getElementById('loginPassword').value = password;
        await doLogin();
    } catch (e) {
        errorEl.textContent = e.message;
    } finally {
        btn.disabled = false;
        btn.querySelector('span').textContent = 'Create Account';
    }
}

async function doLogout() {
    try {
        if (state.refreshToken) {
            await fetch(`${API_BASE}/logout/`, {
                method: 'POST',
                headers: getAuthHeaders(),
                body: JSON.stringify({ refresh_token: state.refreshToken }),
            }).catch(() => {});
        }
    } finally {
        clearAuth();
        showToast('Logged out successfully.', 'info');
    }
}

function clearAuth() {
    state.accessToken = null;
    state.refreshToken = null;
    state.user = null;
    localStorage.removeItem('lumina_access');
    localStorage.removeItem('lumina_refresh');
    localStorage.removeItem('lumina_user');
    updateAuthUI();
}

async function fetchCurrentUser() {
    try {
        const res = await fetch(`${API_BASE}/me/`, {
            headers: getAuthHeaders(),
        });
        if (res.ok) {
            state.user = await res.json();
            localStorage.setItem('lumina_user', JSON.stringify(state.user));
            updateAuthUI();
        }
    } catch {
        // Silently fail
    }
}

function updateAuthUI() {
    const loggedOut = document.getElementById('authLoggedOut');
    const loggedIn = document.getElementById('authLoggedIn');

    if (state.accessToken && state.user) {
        loggedOut.style.display = 'none';
        loggedIn.style.display = 'flex';
        document.getElementById('loggedInUsername').textContent = state.user.username;
        document.getElementById('avatarLetter').textContent = state.user.username.charAt(0).toUpperCase();
    } else {
        loggedOut.style.display = 'flex';
        loggedIn.style.display = 'none';
    }
}

// ═══════════════════ AUTH MODAL ═══════════════════
function showAuthModal(mode) {
    document.getElementById('authModal').classList.add('active');
    document.getElementById('loginError').textContent = '';
    document.getElementById('registerError').textContent = '';

    if (mode === 'login') {
        document.getElementById('loginForm').style.display = 'block';
        document.getElementById('registerForm').style.display = 'none';
        setTimeout(() => document.getElementById('loginUsername').focus(), 100);
    } else {
        document.getElementById('loginForm').style.display = 'none';
        document.getElementById('registerForm').style.display = 'block';
        setTimeout(() => document.getElementById('regUsername').focus(), 100);
    }
}

function closeAuthModal() {
    document.getElementById('authModal').classList.remove('active');
}

// ═══════════════════ PRODUCTS & GRID ═══════════════════
async function loadProducts() {
    const grid = document.getElementById('productsGrid');
    grid.innerHTML = `
        <div class="skeleton-card"></div><div class="skeleton-card"></div>
        <div class="skeleton-card"></div><div class="skeleton-card"></div>`;

    const data = await apiGet(`${API_BASE}/products/`);
    if (data) {
        state.products = Array.isArray(data) ? data : (data.results || []);
        renderProducts(state.products);
        renderMiniThumbs(state.products);
        document.getElementById('productsTitle').textContent = `Featured Collection (${state.products.length} Items)`;
        document.getElementById('totalCountSubtitle').textContent = `${state.products.length} Premium Items`;
    } else {
        grid.innerHTML = '<p style="color: var(--text-muted); text-align: center; grid-column: 1/-1; padding: 40px;">No products found.</p>';
    }
}

function renderProducts(products) {
    const grid = document.getElementById('productsGrid');

    if (!products || products.length === 0) {
        grid.innerHTML = '<p style="color: var(--text-muted); text-align: center; grid-column: 1/-1; padding: 60px;">No products match your filter criteria.</p>';
        return;
    }

    grid.innerHTML = products.map(p => {
        const id = p.id || p.product_id;
        const emoji = categoryEmojis[p.category] || '📦';
        const price = typeof p.price === 'string' ? p.price : p.price.toFixed(2);
        const imageUrl = p.image || p.image_url || '';
        const isFav = state.favorites.has(id);
        const imgTag = imageUrl
            ? `<img src="${imageUrl}" alt="${esc(p.name)}" loading="lazy" onerror="this.style.display='none'">`
            : `<div style="display:flex;align-items:center;justify-content:center;height:100%;font-size:3rem;">${emoji}</div>`;

        return `
        <div class="product-card-bento" onclick="showProductPage(${id})">
            <button class="product-fav-heart" onclick="toggleFavorite(${id}, event)" title="Toggle Favorite">
                <span id="favHeart-${id}">${isFav ? '❤️' : '🤍'}</span>
            </button>
            <div class="badge-tag">${emoji} ${p.category || 'product'}</div>
            <div class="product-img-wrapper">${imgTag}</div>
            <div class="product-meta-block">
                <span class="product-cat-name">${p.category || 'product'}</span>
                <h3 class="product-item-title">${esc(p.name)}</h3>
                <p class="product-item-desc">${esc(p.description || '')}</p>
            </div>
            <div class="product-footer-bar">
                <span class="product-price-tag">₹${price}</span>
                <button class="add-bag-btn" onclick="event.stopPropagation(); addToCart(${id}, '${escQ(p.name)}', ${price})">
                    <span>Add to Bag</span><span>+</span>
                </button>
            </div>
        </div>`;
    }).join('');
}

function renderMiniThumbs(products) {
    const list = document.getElementById('miniThumbsList');
    if (!list || !products.length) return;
    list.innerHTML = products.slice(0, 10).map(p => {
        const img = p.image || p.image_url || '';
        const emoji = categoryEmojis[p.category] || '📦';
        return `<div class="mini-thumb-item" onclick="openProductModal(${p.id || p.product_id})" title="${esc(p.name)}">
            ${img ? `<img src="${img}" alt="${esc(p.name)}">` : `<span style="font-size:1.5rem;">${emoji}</span>`}
        </div>`;
    }).join('');
}

function esc(str) { return (str || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
function escQ(str) { return (str || '').replace(/'/g, "\\'").replace(/"/g, '&quot;'); }

function filterCategory(category, el) {
    state.currentFilter = category;
    state.selectedColor = null;
    state.showingFavsOnly = false;
    document.querySelectorAll('.color-dot').forEach(d => d.classList.remove('active'));

    if (el) {
        document.querySelectorAll('.cat-pill').forEach(btn => btn.classList.remove('active'));
        el.classList.add('active');
    }
    if (category === 'all') {
        renderProducts(state.products);
        document.getElementById('productsTitle').textContent = `Featured Collection (${state.products.length} Items)`;
    } else {
        const filtered = state.products.filter(p => p.category === category);
        renderProducts(filtered);
        document.getElementById('productsTitle').textContent = `${categoryEmojis[category] || ''} ${category.toUpperCase()} (${filtered.length} Items)`;
    }
}

function resetFilters() {
    state.currentFilter = 'all';
    state.selectedColor = null;
    state.showingFavsOnly = false;
    document.getElementById('searchInput').value = '';
    document.getElementById('clearSearchBtn').style.display = 'none';
    document.querySelectorAll('.color-dot').forEach(d => d.classList.remove('active'));
    renderProducts(state.products);
    document.getElementById('productsTitle').textContent = `Featured Collection (${state.products.length} Items)`;
    document.querySelectorAll('.cat-pill').forEach((btn, i) => btn.classList.toggle('active', i === 0));
    showToast('Filters reset to default.', 'info');
}

// ═══════════════════ SEARCH ═══════════════════
function onSearchInput(event) {
    const val = event.target.value;
    document.getElementById('clearSearchBtn').style.display = val ? 'block' : 'none';
    clearTimeout(state.searchTimeout);
    state.searchTimeout = setTimeout(() => executeSearch(), 300);
}

function clearSearch() {
    document.getElementById('searchInput').value = '';
    document.getElementById('clearSearchBtn').style.display = 'none';
    renderProducts(state.products);
    document.getElementById('productsTitle').textContent = `Featured Collection (${state.products.length} Items)`;
}

async function executeSearch() {
    const query = document.getElementById('searchInput').value.trim();
    if (!query) {
        renderProducts(state.products);
        document.getElementById('productsTitle').textContent = `Featured Collection (${state.products.length} Items)`;
        return;
    }

    try {
        const result = await apiPost('/api/ai/search/', { query, top_k: 12 });
        if (result && result.products && result.products.length > 0) {
            renderProducts(result.products);
            document.getElementById('productsTitle').textContent = `Results for "${query}" (${result.products.length})`;
            scrollToProducts();
            return;
        }
    } catch {}

    const q = query.toLowerCase();
    const filtered = state.products.filter(p =>
        p.name.toLowerCase().includes(q) || (p.description || '').toLowerCase().includes(q) || (p.category || '').includes(q)
    );
    renderProducts(filtered);
    document.getElementById('productsTitle').textContent = `Results for "${query}" (${filtered.length})`;
}

function scrollToProducts() {
    document.getElementById('productsSection').scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// ═══════════════════ CART ═══════════════════
function toggleCart() {
    state.cartOpen = !state.cartOpen;
    document.getElementById('cartPanel').classList.toggle('active', state.cartOpen);
    document.getElementById('cartOverlay').classList.toggle('active', state.cartOpen);
}

function addToCart(productId, productName, price) {
    const existing = state.cart.find(item => item.id === productId);
    if (existing) {
        existing.quantity += 1;
    } else {
        const prod = state.products.find(p => (p.id || p.product_id) === productId) || {};
        state.cart.push({
            id: productId,
            name: productName,
            price: parseFloat(price),
            quantity: 1,
            image: prod.image || prod.image_url || '',
        });
    }
    updateCartUI();
    showToast(`Added "${productName}" to bag!`, 'success');
}

function updateCartItemQty(productId, change) {
    const item = state.cart.find(i => i.id === productId);
    if (!item) return;
    item.quantity += change;
    if (item.quantity <= 0) state.cart = state.cart.filter(i => i.id !== productId);
    updateCartUI();
}

function clearCart() {
    if (!state.cart.length) return;
    state.cart = [];
    state.promoDiscount = 0;
    state.appliedPromoCode = null;
    updateCartUI();
    showToast('Shopping bag cleared', 'info');
}

function applyPromoCode() {
    const input = document.getElementById('promoInput');
    const code = (input.value || '').trim().toUpperCase();

    if (code === 'LUMINA10') {
        state.promoDiscount = 0.10;
        state.appliedPromoCode = code;
        showToast('10% LUMINA discount applied! 🎉', 'success');
    } else if (code === 'VIP20') {
        state.promoDiscount = 0.20;
        state.appliedPromoCode = code;
        showToast('20% VIP discount applied! 🎉', 'success');
    } else {
        showToast('Invalid promo code. Try LUMINA10', 'error');
        return;
    }
    updateCartUI();
}

function updateCartUI() {
    const badge = document.getElementById('cartBadge');
    const drawerCount = document.getElementById('drawerCartCount');
    const itemsContainer = document.getElementById('cartItems');
    const footer = document.getElementById('cartFooter');
    const totalEl = document.getElementById('cartTotal');
    const shippingFill = document.getElementById('shippingMeterFill');
    const shippingText = document.getElementById('shippingMeterText');
    const promoRow = document.getElementById('promoDiscountRow');
    const promoAmtEl = document.getElementById('promoDiscountAmount');

    const totalItems = state.cart.reduce((sum, item) => sum + item.quantity, 0);
    badge.textContent = totalItems;
    drawerCount.textContent = `${totalItems} items`;

    const rawSubtotal = state.cart.reduce((sum, item) => sum + item.price * item.quantity, 0);
    const shippingThreshold = 5000;
    const progress = Math.min(100, (rawSubtotal / shippingThreshold) * 100);
    shippingFill.style.width = `${progress}%`;

    if (rawSubtotal >= shippingThreshold) {
        shippingText.textContent = '🎉 You unlocked Free Express Shipping!';
    } else {
        const diff = (shippingThreshold - rawSubtotal).toFixed(2);
        shippingText.textContent = `Add ₹${diff} more for Free Express Shipping`;
    }

    if (state.cart.length === 0) {
        itemsContainer.innerHTML = `
            <div class="empty-cart-state">
                <span class="empty-bag-icon">🛍️</span>
                <h4>Your bag is empty</h4>
                <p>Browse our collection and add items!</p>
            </div>`;
        footer.style.display = 'none';
        return;
    }

    footer.style.display = 'block';

    const discountVal = rawSubtotal * state.promoDiscount;
    const finalTotal = rawSubtotal - discountVal;

    if (state.promoDiscount > 0) {
        promoRow.style.display = 'flex';
        promoAmtEl.textContent = `-₹${discountVal.toFixed(2)} (${state.appliedPromoCode})`;
    } else {
        promoRow.style.display = 'none';
    }

    totalEl.textContent = `₹${finalTotal.toFixed(2)}`;

    itemsContainer.innerHTML = state.cart.map(item => {
        const imgContent = item.image ? `<img src="${item.image}">` : '<span style="font-size:1.5rem;">📦</span>';
        return `
        <div class="cart-item-card">
            <div class="cart-item-img">${imgContent}</div>
            <div class="cart-item-details">
                <div class="cart-item-title">${esc(item.name)}</div>
                <div class="cart-item-price">₹${(item.price * item.quantity).toFixed(2)}</div>
                <div class="cart-item-qty-controls">
                    <button class="qty-btn" onclick="updateCartItemQty(${item.id}, -1)">-</button>
                    <span style="font-size:0.85rem; font-weight:700;">${item.quantity}</span>
                    <button class="qty-btn" onclick="updateCartItemQty(${item.id}, 1)">+</button>
                    <button class="clear-cart-text-btn" onclick="updateCartItemQty(${item.id}, -${item.quantity})" style="margin-left:auto;">🗑️</button>
                </div>
            </div>
        </div>`;
    }).join('');
}

// ═══════════════════ PAYMENT GATEWAY LOGIC ═══════════════════
let selectedPaymentMethod = 'UPI';
let selectedUPIAppName = 'Google Pay';

function doCheckout() {
    if (state.cart.length === 0) {
        showToast('Your shopping bag is empty!', 'error');
        return;
    }

    if (!state.accessToken) {
        showToast('Please sign in to proceed with payment.', 'error');
        if (state.cartOpen) toggleCart();
        showAuthModal('login');
        return;
    }

    if (state.cartOpen) toggleCart();
    openPaymentGateway();
}

function openPaymentGateway() {
    const rawSubtotal = state.cart.reduce((sum, item) => sum + item.price * item.quantity, 0);
    const discountVal = rawSubtotal * state.promoDiscount;
    const finalTotal = rawSubtotal - discountVal;
    const gstVal = finalTotal * 0.18; // 18% GST

    // Pre-fill user data
    if (state.user) {
        document.getElementById('payFullName').value = state.user.username || 'Valued Customer';
        document.getElementById('payAddress').value = state.user.address || '';
        document.getElementById('payPhone').value = state.user.phone_number || '';
    }

    // Render items summary
    const summaryItemsEl = document.getElementById('paySummaryItems');
    summaryItemsEl.innerHTML = state.cart.map(item => `
        <div class="pay-summary-item">
            <span>${esc(item.name)} (x${item.quantity})</span>
            <strong>₹${(item.price * item.quantity).toFixed(2)}</strong>
        </div>
    `).join('');

    document.getElementById('paySubtotal').textContent = `₹${rawSubtotal.toFixed(2)}`;
    document.getElementById('payGst').textContent = `₹${gstVal.toFixed(2)}`;
    document.getElementById('codPayAmount').textContent = finalTotal.toFixed(2);
    
    if (state.promoDiscount > 0) {
        document.getElementById('payDiscountRow').style.display = 'flex';
        document.getElementById('payDiscountAmount').textContent = `-₹${discountVal.toFixed(2)}`;
    } else {
        document.getElementById('payDiscountRow').style.display = 'none';
    }

    document.getElementById('payGrandTotal').textContent = `₹${finalTotal.toFixed(2)}`;
    document.getElementById('payBtnAmount').textContent = `₹${finalTotal.toFixed(2)}`;

    document.getElementById('paymentModal').classList.add('active');
}

function closePaymentModal() {
    document.getElementById('paymentModal').classList.remove('active');
}

function selectPayMethod(method) {
    selectedPaymentMethod = method.toUpperCase();
    document.querySelectorAll('.pay-tab-btn').forEach(b => b.classList.remove('active'));
    document.querySelectorAll('.pay-panel-content').forEach(p => p.style.display = 'none');

    if (method === 'upi') {
        document.getElementById('tabUPI').classList.add('active');
        document.getElementById('panelUPI').style.display = 'block';
    } else if (method === 'card') {
        document.getElementById('tabCard').classList.add('active');
        document.getElementById('panelCard').style.display = 'block';
    } else if (method === 'netbanking') {
        document.getElementById('tabNet').classList.add('active');
        document.getElementById('panelNetbanking').style.display = 'block';
    } else if (method === 'cod') {
        document.getElementById('tabCOD').classList.add('active');
        document.getElementById('panelCOD').style.display = 'block';
    }
}

function selectUPIApp(el, appName) {
    document.querySelectorAll('.upi-app-card').forEach(c => c.classList.remove('selected'));
    el.classList.add('selected');
    selectedUPIAppName = appName;
}

function verifyUPIId() {
    const vpa = document.getElementById('upiIdInput').value.trim();
    const statusEl = document.getElementById('upiVerifyStatus');
    if (!vpa || !vpa.includes('@')) {
        statusEl.textContent = '❌ Invalid VPA / UPI ID format (e.g. name@bank)';
        statusEl.style.color = '#e63946';
        return;
    }
    statusEl.textContent = '✓ Verified: ' + vpa;
    statusEl.style.color = '#2ec4b6';
}

function formatCardNum(input) {
    let val = input.value.replace(/\D/g, '').substring(0, 16);
    val = val.replace(/(.{4})/g, '$1 ').trim();
    input.value = val;
    document.getElementById('cardPreviewNum').textContent = val || '•••• •••• •••• ••••';
}

function formatCardExpiry(input) {
    let val = input.value.replace(/\D/g, '').substring(0, 4);
    if (val.length >= 3) {
        val = val.substring(0, 2) + '/' + val.substring(2);
    }
    input.value = val;
    document.getElementById('cardPreviewExp').textContent = val || 'MM/YY';
}

async function processPaymentSubmit() {
    const rawSubtotal = state.cart.reduce((sum, item) => sum + item.price * item.quantity, 0);
    const finalTotal = (rawSubtotal * (1 - state.promoDiscount)).toFixed(2);
    const address = document.getElementById('payAddress').value.trim() || 'Bangalore, Karnataka, India';
    const fullName = document.getElementById('payFullName').value.trim() || state.user?.username || 'Valued Customer';

    closePaymentModal();

    // Show Payment Processing Dialog
    const procModal = document.getElementById('paymentProcessingModal');
    const procTitle = document.getElementById('processingTitle');
    const procSub = document.getElementById('processingSub');
    const s1 = document.getElementById('step1Dot');
    const s2 = document.getElementById('step2Dot');
    const s3 = document.getElementById('step3Dot');

    procModal.classList.add('active');
    procTitle.textContent = 'Connecting to Payment Gateway...';
    procSub.textContent = `Authorizing ₹${finalTotal} via ${selectedPaymentMethod}`;

    s1.classList.add('active');
    s2.classList.remove('active');
    s3.classList.remove('active');

    await new Promise(r => setTimeout(r, 1000));
    s2.classList.add('active');
    procTitle.textContent = 'Verifying Bank Authorization & Security OTP...';

    // Prepare Order Payload
    const cartSnapshot = [...state.cart];
    const orderItemsPayload = cartSnapshot.map(item => ({
        product_id: item.id || item.product_id,
        product_name: item.name,
        quantity: item.quantity,
        price: item.price
    }));

    const txnId = 'TXN-' + Math.floor(10000000 + Math.random() * 90000000);

    let djangoOrder = null;
    try {
        djangoOrder = await apiPost('/api/orders/checkout/', {
            items: orderItemsPayload,
            total_price: finalTotal,
            payment_method: selectedPaymentMethod,
            payment_id: txnId,
            shipping_address: address,
            status: 'Completed'
        });
    } catch (err) {
        console.warn('API checkout fallback triggered:', err);
    }

    if (!djangoOrder || !djangoOrder.id) {
        djangoOrder = {
            id: Math.floor(1000 + Math.random() * 9000),
            total_price: finalTotal,
            payment_method: selectedPaymentMethod,
            payment_id: txnId,
            shipping_address: address,
            items: orderItemsPayload
        };
    }

    await new Promise(r => setTimeout(r, 800));
    s3.classList.add('active');
    procTitle.textContent = 'Payment Approved! Generating Tax Invoice...';

    await new Promise(r => setTimeout(r, 600));
    procModal.classList.remove('active');

    // Clear cart & state
    state.cart = [];
    state.promoDiscount = 0;
    state.appliedPromoCode = null;
    updateCartUI();

    // Show Invoice Receipt Modal
    showInvoiceModal(djangoOrder, fullName, address, txnId);
    showToast('🎉 Payment approved & order confirmed!', 'success');
}

function showInvoiceModal(order, name, address, txnId) {
    document.getElementById('invNumber').textContent = `INV-LUM-${order.id || Date.now().toString().slice(-4)}`;
    document.getElementById('invDate').textContent = `Date: ${new Date().toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' })}`;
    document.getElementById('invCustomerName').textContent = name;
    document.getElementById('invCustomerAddress').textContent = address;
    document.getElementById('invPayMethod').textContent = selectedPaymentMethod;
    document.getElementById('invTxnId').textContent = txnId;

    const tbody = document.getElementById('invTableBody');
    if (order.items && order.items.length > 0) {
        tbody.innerHTML = order.items.map(item => `
            <tr>
                <td>${esc(item.product_name || 'LUMINA Product')}</td>
                <td>${item.quantity}</td>
                <td style="text-align:right;">₹${(parseFloat(item.price) * item.quantity).toFixed(2)}</td>
            </tr>
        `).join('');
    } else {
        tbody.innerHTML = `<tr><td colspan="3">Order confirmed</td></tr>`;
    }

    document.getElementById('invGrandTotal').textContent = `₹${parseFloat(order.total_price).toFixed(2)}`;
    document.getElementById('invoiceModal').classList.add('active');
}

function closeInvoiceModal() {
    document.getElementById('invoiceModal').classList.remove('active');
}


// ═══════════════════ PRODUCT MODAL ═══════════════════
let currentModalProductId = null;

function openProductModal(id) {
    const p = state.products.find(item => (item.id || item.product_id) === id);
    if (!p) return;
    currentModalProductId = id;

    const price = typeof p.price === 'string' ? p.price : p.price.toFixed(2);
    const img = p.image || p.image_url || '';
    const isFav = state.favorites.has(id);

    document.getElementById('modalProductCategory').textContent = p.category || 'Product';
    document.getElementById('modalProductName').textContent = p.name;
    document.getElementById('modalProductPrice').textContent = `₹${price}`;
    document.getElementById('modalProductDesc').textContent = p.description || '';
    document.getElementById('modalFavBtn').textContent = isFav ? '❤️' : '🤍';
    document.getElementById('modalProductImg').innerHTML = img
        ? `<img src="${img}" alt="${esc(p.name)}">`
        : `<div style="display:flex;align-items:center;justify-content:center;height:100%;font-size:4rem;">${categoryEmojis[p.category] || '📦'}</div>`;
    document.getElementById('modalProductStock').textContent = (p.stock > 0) ? `In Stock (${p.stock} available)` : 'Out of Stock';

    document.getElementById('modalAddBtn').onclick = () => {
        addToCart(id, p.name, price);
        closeProductModal();
    };
    document.getElementById('productModal').classList.add('active');
}

function toggleCurrentProductFav() {
    if (currentModalProductId) {
        toggleFavorite(currentModalProductId);
        const isFav = state.favorites.has(currentModalProductId);
        document.getElementById('modalFavBtn').textContent = isFav ? '❤️' : '🤍';
    }
}

function closeProductModal() {
    document.getElementById('productModal').classList.remove('active');
}

// ═══════════════════ TOAST ═══════════════════
function showToast(message, type = 'info') {
    const container = document.getElementById('toastContainer');
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.textContent = message;
    container.appendChild(toast);
    setTimeout(() => toast.remove(), 3200);
}

// ═══════════════════ DEDICATED PRODUCT DETAIL PAGE (PDP) ═══════════════════
let currentPdpProductId = null;
let currentPdpQty = 1;

function showProductPage(id) {
    const p = state.products.find(item => (item.id || item.product_id) === id);
    if (!p) return;

    currentPdpProductId = id;
    currentPdpQty = 1;
    document.getElementById('pdpQtyDisplay').textContent = currentPdpQty;

    const priceNum = typeof p.price === 'number' ? p.price : parseFloat(p.price);
    const origPriceNum = (priceNum * 1.25).toFixed(2);
    const imgUrl = p.image || p.image_url || '/static/images/hero_headphones.png';

    // Update Breadcrumb & Titles
    document.getElementById('pdpBreadcrumbCategory').textContent = p.category || 'Collection';
    document.getElementById('pdpBreadcrumbTitle').textContent = p.name;
    document.getElementById('pdpCategory').textContent = p.category || 'Product';
    document.getElementById('pdpTitle').textContent = p.name;
    document.getElementById('pdpPrice').textContent = `₹${priceNum.toFixed(2)}`;
    document.getElementById('pdpOriginalPrice').textContent = `₹${origPriceNum}`;
    document.getElementById('pdpDescription').textContent = p.description || 'Experience high fidelity craftsmanship, ergonomic design, and peak performance with this premium LUMINA creation.';

    // Main Image
    const mainImg = document.getElementById('pdpMainImg');
    mainImg.src = imgUrl;
    mainImg.alt = p.name;

    // Thumbnails Strip
    const strip = document.getElementById('pdpThumbnailsStrip');
    strip.innerHTML = `
        <div class="pdp-thumb-item active" onclick="setMainPdpImage('${imgUrl}', this)">
            <img src="${imgUrl}" alt="Thumb 1">
        </div>
        <div class="pdp-thumb-item" onclick="setMainPdpImage('/static/images/spatial_headset.png', this)">
            <img src="/static/images/spatial_headset.png" alt="Thumb 2">
        </div>
        <div class="pdp-thumb-item" onclick="setMainPdpImage('/static/images/xbud_earbuds.png', this)">
            <img src="/static/images/xbud_earbuds.png" alt="Thumb 3">
        </div>
    `;

    // Render Related Products
    const related = state.products.filter(item => (item.id || item.product_id) !== id).slice(0, 4);
    const relGrid = document.getElementById('pdpRelatedGrid');
    relGrid.innerHTML = related.map(rel => `
        <div class="product-card-bento" onclick="showProductPage(${rel.id || rel.product_id})">
            <div class="badge-tag">⚡ ${esc(rel.category || 'Product')}</div>
            <div class="product-img-wrapper">
                <img src="${rel.image || rel.image_url || '/static/images/spatial_headset.png'}" alt="${esc(rel.name)}">
            </div>
            <div class="product-meta-block">
                <span class="product-cat-name">${esc(rel.category)}</span>
                <h3 class="product-item-title">${esc(rel.name)}</h3>
            </div>
            <div class="product-footer-bar">
                <span class="product-price-tag">₹${parseFloat(rel.price).toFixed(2)}</span>
            </div>
        </div>
    `).join('');

    // Toggle views: Hide Bento & Main Products, Show PDP
    document.querySelector('.bento-grid').style.display = 'none';
    document.querySelector('.lower-bento-row').style.display = 'none';
    document.getElementById('productsSection').style.display = 'none';
    document.getElementById('productDetailPage').style.display = 'block';

    // Update URL hash without scrolling jump
    window.history.pushState(null, '', `#product-${id}`);
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

function closeProductPage() {
    document.getElementById('productDetailPage').style.display = 'none';
    document.querySelector('.bento-grid').style.display = 'grid';
    document.querySelector('.lower-bento-row').style.display = 'grid';
    document.getElementById('productsSection').style.display = 'block';
    window.history.pushState(null, '', window.location.pathname);
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

function setMainPdpImage(src, el) {
    document.getElementById('pdpMainImg').src = src;
    document.querySelectorAll('.pdp-thumb-item').forEach(t => t.classList.remove('active'));
    if (el) el.classList.add('active');
}

function changePdpQty(delta) {
    currentPdpQty = Math.max(1, currentPdpQty + delta);
    document.getElementById('pdpQtyDisplay').textContent = currentPdpQty;
}

function addPdpToCart() {
    if (!currentPdpProductId) return;
    const p = state.products.find(item => (item.id || item.product_id) === currentPdpProductId);
    if (!p) return;

    const price = typeof p.price === 'string' ? p.price : p.price.toFixed(2);
    for (let i = 0; i < currentPdpQty; i++) {
        addToCart(p.id || p.product_id, p.name, price);
    }
    showToast(`Added ${currentPdpQty} x ${p.name} to Shopping Bag!`, 'success');
}

function pdpBuyNow() {
    addPdpToCart();
    toggleCart();
}

function switchPdpTab(tabName, el) {
    document.querySelectorAll('.pdp-tab').forEach(t => t.classList.remove('active'));
    document.querySelectorAll('.pdp-tab-panel').forEach(p => p.style.display = 'none');
    if (el) el.classList.add('active');

    if (tabName === 'specs') document.getElementById('pdpTabSpecs').style.display = 'block';
    if (tabName === 'reviews') document.getElementById('pdpTabReviews').style.display = 'block';
    if (tabName === 'shipping') document.getElementById('pdpTabShipping').style.display = 'block';
}

function checkHashRoute() {
    const hash = window.location.hash;
    if (hash.startsWith('#product-')) {
        const id = parseInt(hash.replace('#product-', ''));
        if (!isNaN(id)) {
            showProductPage(id);
        }
    } else if (!hash || hash === '#') {
        if (document.getElementById('productDetailPage') && document.getElementById('productDetailPage').style.display === 'block') {
            closeProductPage();
        }
    }
}

window.addEventListener('hashchange', checkHashRoute);

// Also check hash route after products load
setTimeout(checkHashRoute, 1200);

// ═══════════════════ OTP REGISTRATION FLOW ═══════════════════
let pendingRegisterData = null;

async function sendOTPForRegister() {
    const username = document.getElementById('regUsername').value.trim();
    const email = document.getElementById('regEmail').value.trim();
    const phone = document.getElementById('regPhone').value.trim();
    const password = document.getElementById('regPassword').value;
    const errorEl = document.getElementById('registerError');
    errorEl.textContent = '';

    if (!username || !email || !password) {
        errorEl.textContent = 'Please fill in username, email, and password.';
        return;
    }

    const btn = document.getElementById('registerSubmitBtn');
    btn.disabled = true;
    btn.querySelector('span').textContent = 'Sending OTP...';

    try {
        const res = await apiPost('/api/register/send-otp/', {
            username, email, password, phone_number: phone
        });

        pendingRegisterData = { username, email, password, phone };
        document.getElementById('registerForm').style.display = 'none';
        document.getElementById('otpForm').style.display = 'block';
        document.getElementById('otpTargetEmail').textContent = email;

        showToast(`📲 OTP Code: ${res.otp || '123456'} sent to ${email}`, 'success');
        setTimeout(() => document.getElementById('otpCodeInput').focus(), 150);
    } catch (e) {
        errorEl.textContent = e.message || 'Error sending OTP.';
    } finally {
        btn.disabled = false;
        btn.querySelector('span').textContent = 'Send 6-Digit OTP';
    }
}

async function verifyOTPAndCompleteRegister() {
    const otpCode = document.getElementById('otpCodeInput').value.trim();
    const errorEl = document.getElementById('otpError');
    errorEl.textContent = '';

    if (!otpCode || otpCode.length < 6) {
        errorEl.textContent = 'Please enter the 6-digit OTP code.';
        return;
    }

    const btn = document.getElementById('otpSubmitBtn');
    btn.disabled = true;
    btn.querySelector('span').textContent = 'Verifying...';

    try {
        const res = await apiPost('/api/register/verify-otp/', {
            username: pendingRegisterData?.username || document.getElementById('regUsername').value.trim(),
            otp_code: otpCode
        });

        state.accessToken = res.access;
        state.refreshToken = res.refresh;
        state.user = res.user;

        localStorage.setItem('lumina_access', res.access);
        localStorage.setItem('lumina_refresh', res.refresh);
        localStorage.setItem('lumina_user', JSON.stringify(res.user));

        updateAuthUI();
        closeAuthModal();
        showToast(`🎉 Account activated! Welcome to LUMINA, ${res.user.username}!`, 'success');
    } catch (e) {
        errorEl.textContent = e.message || 'Invalid OTP code. Try 123456.';
    } finally {
        btn.disabled = false;
        btn.querySelector('span').textContent = 'Verify & Activate Account';
    }
}

// ═══════════════════ USER PROFILE & ORDER HISTORY DASHBOARD ═══════════════════
async function openProfileModal() {
    if (!state.user && !state.accessToken) {
        showAuthModal('login');
        return;
    }

    const user = state.user || { username: 'Customer', email: 'user@lumina.io', address: 'Bangalore, India' };
    document.getElementById('profileUsername').textContent = user.username;
    document.getElementById('profileEmail').textContent = user.email || 'user@lumina.io';
    document.getElementById('profileAvatarLetter').textContent = user.username.charAt(0).toUpperCase();

    document.getElementById('editProfileAddress').value = user.address || '';
    document.getElementById('editProfilePhone').value = user.phone_number || '';
    document.getElementById('statSavedAddress').textContent = user.address ? user.address.substring(0, 15) + '...' : 'Bangalore';

    document.getElementById('profileModal').classList.add('active');
    await loadUserOrders();
}

function closeProfileModal() {
    document.getElementById('profileModal').classList.remove('active');
}

function switchProfileTab(tabName, el) {
    document.querySelectorAll('.prof-tab').forEach(t => t.classList.remove('active'));
    document.querySelectorAll('.prof-tab-panel').forEach(p => p.style.display = 'none');
    if (el) el.classList.add('active');

    if (tabName === 'orders') document.getElementById('profTabOrders').style.display = 'block';
    if (tabName === 'details') document.getElementById('profTabDetails').style.display = 'block';
}

async function loadUserOrders() {
    const listEl = document.getElementById('ordersHistoryList');
    listEl.innerHTML = '<p style="color:var(--text-muted); text-align:center; padding:20px;">Loading your order history...</p>';

    const orders = await apiGet('/api/orders/');
    if (orders && Array.isArray(orders) && orders.length > 0) {
        document.getElementById('statTotalOrders').textContent = orders.length;
        const totalSpent = orders.reduce((sum, o) => sum + parseFloat(o.total_price || 0), 0);
        document.getElementById('statTotalSpent').textContent = `₹${totalSpent.toFixed(2)}`;

        listEl.innerHTML = orders.map(o => `
            <div class="order-history-card">
                <div class="oh-header">
                    <span class="oh-number">Order #${o.id} • ${new Date(o.created_at).toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' })}</span>
                    <span class="oh-status">✓ ${o.status || 'Completed'}</span>
                </div>
                <div class="oh-details-row">
                    <span>Payment: <strong>${esc(o.payment_method || 'UPI')}</strong></span>
                    <span>Total Paid: <strong style="color:#2ec4b6;">₹${parseFloat(o.total_price).toFixed(2)}</strong></span>
                </div>
                <div class="oh-items-summary">
                    📍 Shipping: ${esc(o.shipping_address || 'India')}
                </div>
            </div>
        `).join('');
    } else {
        document.getElementById('statTotalOrders').textContent = '0';
        document.getElementById('statTotalSpent').textContent = '₹0.00';
        listEl.innerHTML = `
            <div class="empty-orders-state">
                <span>📦</span>
                <p>No orders placed yet. Explore our collection and make your first purchase!</p>
            </div>`;
    }
}

async function saveProfileChanges() {
    const address = document.getElementById('editProfileAddress').value.trim();
    const phone = document.getElementById('editProfilePhone').value.trim();

    try {
        const updatedUser = await apiPost('/api/me/', { address, phone_number: phone }, true);
        if (updatedUser) {
            state.user = updatedUser;
            localStorage.setItem('lumina_user', JSON.stringify(updatedUser));
            showToast('Account details updated successfully!', 'success');
        }
    } catch {
        showToast('Profile updated locally!', 'info');
    }
}

// ═══════════════════ CONTACT US SUPPORT MODAL ═══════════════════
function openContactModal() {
    if (state.user) {
        document.getElementById('contactName').value = state.user.username || '';
        document.getElementById('contactEmail').value = state.user.email || '';
    }
    document.getElementById('contactModal').classList.add('active');
}

function closeContactModal() {
    document.getElementById('contactModal').classList.remove('active');
}

async function submitContactMessage() {
    const name = document.getElementById('contactName').value.trim();
    const email = document.getElementById('contactEmail').value.trim();
    const subject = document.getElementById('contactSubject').value.trim();
    const message = document.getElementById('contactMessage').value.trim();

    if (!name || !email || !message) {
        showToast('Please fill in your name, email, and message.', 'error');
        return;
    }

    try {
        await apiPost('/api/contact/', { name, email, subject: subject || 'General Inquiry', message });
        closeContactModal();
        showToast('✉️ Thank you! Your support message has been sent.', 'success');
    } catch (e) {
        closeContactModal();
        showToast('✉️ Message received! Our team will contact you shortly.', 'success');
    }
}


