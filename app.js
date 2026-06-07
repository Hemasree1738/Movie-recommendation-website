// ─────────────────────────────────────────
// CineMatch Application Logic
// ─────────────────────────────────────────

// Global State
let moviesList = [];
let selectedGenres = [];
let activeTab = 'movies'; // 'movies' or 'genres'
let geminiApiKey = localStorage.getItem('gemini_api_key') || '';

// Genre Database definitions
const GENRES = [
  { name: 'Action', icon: '💥' },
  { name: 'Comedy', icon: '😂' },
  { name: 'Drama', icon: '🎭' },
  { name: 'Sci-Fi', icon: '🚀' },
  { name: 'Horror', icon: '👻' },
  { name: 'Romance', icon: '💖' },
  { name: 'Thriller', icon: '🔪' },
  { name: 'Animation', icon: '🎨' },
  { name: 'Documentary', icon: '📹' },
  { name: 'Mystery', icon: '🔍' },
  { name: 'Adventure', icon: '🤠' },
  { name: 'Fantasy', icon: '🔮' }
];

// UI Elements Cache
const el = {
  apiStatus: document.getElementById('api-status'),
  settingsToggle: document.getElementById('settings-toggle'),
  settingsModal: document.getElementById('settings-modal'),
  settingsClose: document.getElementById('settings-close'),
  geminiKeyInput: document.getElementById('gemini-key'),
  keySave: document.getElementById('key-save'),
  keyClear: document.getElementById('key-clear'),
  logoBtn: document.getElementById('logo-btn'),

  // Filters
  ratingSlider: document.getElementById('rating-slider'),
  ratingVal: document.getElementById('rating-val'),

  // Tabs
  tabBtnMovies: document.getElementById('tab-btn-movies'),
  tabBtnGenres: document.getElementById('tab-btn-genres'),
  panelMovies: document.getElementById('panel-movies'),
  panelGenres: document.getElementById('panel-genres'),

  // Inputs
  movieInput: document.getElementById('movie-input'),
  tagsInputContainer: document.querySelector('.tags-input-container'),
  movieTagsList: document.getElementById('movie-tags-list'),
  genresContainer: document.getElementById('genres-container'),
  btnSearchMovies: document.getElementById('btn-search-movies'),
  btnSearchGenres: document.getElementById('btn-search-genres'),

  // Results
  resultsTitle: document.getElementById('results-title'),
  resultsCount: document.getElementById('results-count'),
  resultsGrid: document.getElementById('results-grid'),
  resultsLoading: document.getElementById('results-loading'),
  resultsEmpty: document.getElementById('results-empty'),
  resultsError: document.getElementById('results-error'),
  errorMessage: document.getElementById('error-message'),
  loadingText: document.getElementById('loading-text'),

  // Screens
  screenSearch: document.getElementById('screen-search'),
  screenResults: document.getElementById('screen-results'),
  btnBackToSearch: document.getElementById('btn-back-to-search')
};

// ─────────────────────────────────────────
// Initialization
// ─────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  // Populate settings input
  if (geminiApiKey) {
    el.geminiKeyInput.value = geminiApiKey;
  }

  // Check backend server & key status
  checkApiStatus();

  // Initialize Event Listeners
  initEventListeners();

  // Render Genres Choice UI
  renderGenresChoice();

  // Initialize Lucide icons
  lucide.createIcons();
});

// ─────────────────────────────────────────
// API & Key Management
// ─────────────────────────────────────────
async function checkApiStatus() {
  const headers = { 'Content-Type': 'application/json' };
  if (geminiApiKey) {
    headers['x-gemini-api-key'] = geminiApiKey;
  }

  try {
    const res = await fetch('/api/status', { headers });
    if (!res.ok) throw new Error('Offline');
    
    const data = await res.json();
    el.apiStatus.className = 'status-badge'; // reset
    
    if (data.has_key) {
      el.apiStatus.classList.add('online');
      el.apiStatus.querySelector('.status-text').innerText = 'AI Connected';
    } else {
      el.apiStatus.classList.add('local-only');
      el.apiStatus.querySelector('.status-text').innerText = 'Local Database Mode';
    }
  } catch (err) {
    el.apiStatus.className = 'status-badge';
    el.apiStatus.querySelector('.status-text').innerText = 'Server Offline';
  }
}

function initEventListeners() {
  // Settings Drawer Toggle
  el.settingsToggle.addEventListener('click', () => {
    el.settingsModal.classList.add('active');
  });

  el.settingsClose.addEventListener('click', () => {
    el.settingsModal.classList.remove('active');
  });

  // Click outside drawer to close
  el.settingsModal.addEventListener('click', (e) => {
    if (e.target === el.settingsModal) {
      el.settingsModal.classList.remove('active');
    }
  });

  // Settings Save/Clear
  el.keySave.addEventListener('click', () => {
    geminiApiKey = el.geminiKeyInput.value.trim();
    if (geminiApiKey) {
      localStorage.setItem('gemini_api_key', geminiApiKey);
    } else {
      localStorage.removeItem('gemini_api_key');
    }
    el.settingsModal.classList.remove('active');
    checkApiStatus();
  });

  el.keyClear.addEventListener('click', () => {
    geminiApiKey = '';
    el.geminiKeyInput.value = '';
    localStorage.removeItem('gemini_api_key');
    el.settingsModal.classList.remove('active');
    checkApiStatus();
  });

  // Refresh page on Logo click
  el.logoBtn.addEventListener('click', () => {
    window.location.reload();
  });

  // Slider change
  el.ratingSlider.addEventListener('input', (e) => {
    el.ratingVal.innerText = parseFloat(e.target.value).toFixed(1);
  });

  // Tab switching
  el.tabBtnMovies.addEventListener('click', () => switchTab('movies'));
  el.tabBtnGenres.addEventListener('click', () => switchTab('genres'));

  // Movie Tags Input handlers
  el.tagsInputContainer.addEventListener('click', () => el.movieInput.focus());

  el.movieInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' || e.key === ',') {
      e.preventDefault();
      addMovieTag();
    }
  });

  el.movieInput.addEventListener('blur', () => {
    addMovieTag();
  });

  // Search buttons
  el.btnSearchMovies.addEventListener('click', fetchMovieRecommendations);
  el.btnSearchGenres.addEventListener('click', fetchGenreRecommendations);

  // Back button click
  el.btnBackToSearch.addEventListener('click', () => {
    showScreen('search');
  });
}

function switchTab(tab) {
  activeTab = tab;
  if (tab === 'movies') {
    el.tabBtnMovies.classList.add('active');
    el.tabBtnGenres.classList.remove('active');
    el.panelMovies.classList.add('active');
    el.panelGenres.classList.remove('active');
  } else {
    el.tabBtnMovies.classList.remove('active');
    el.tabBtnGenres.classList.add('active');
    el.panelMovies.classList.remove('active');
    el.panelGenres.classList.add('active');
  }
}

function showScreen(screenName) {
  if (screenName === 'search') {
    el.screenSearch.classList.remove('hidden');
    el.screenResults.classList.add('hidden');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  } else {
    el.screenSearch.classList.add('hidden');
    el.screenResults.classList.remove('hidden');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }
}

// ─────────────────────────────────────────
// Movie Tags Input Controller
// ─────────────────────────────────────────
function addMovieTag() {
  const value = el.movieInput.value.trim();
  if (!value) return;

  // Split by comma if any
  const titles = value.split(',').map(t => t.trim()).filter(t => t.length > 0);
  
  titles.forEach(title => {
    const isDup = moviesList.some(m => m.toLowerCase() === title.toLowerCase());
    if (!isDup) {
      moviesList.push(title);
    }
  });

  el.movieInput.value = '';
  renderMovieTags();
}

function removeMovieTag(index) {
  moviesList.splice(index, 1);
  renderMovieTags();
}

// Global hook for onclick inside tag elements
window.removeMovieTag = removeMovieTag;

function renderMovieTags() {
  el.movieTagsList.innerHTML = '';
  moviesList.forEach((movie, index) => {
    const pill = document.createElement('div');
    pill.className = 'tag-pill';
    pill.innerHTML = `
      <span>${movie}</span>
      <button onclick="removeMovieTag(${index})"><i data-lucide="x" style="width: 14px; height: 14px;"></i></button>
    `;
    el.movieTagsList.appendChild(pill);
  });
  lucide.createIcons();
}

// ─────────────────────────────────────────
// Genre Choice UI Controller
// ─────────────────────────────────────────
function renderGenresChoice() {
  el.genresContainer.innerHTML = '';
  GENRES.forEach(genre => {
    const card = document.createElement('div');
    card.className = 'genre-card';
    card.dataset.genre = genre.name;
    
    card.innerHTML = `
      <span class="genre-icon">${genre.icon}</span>
      <span class="genre-name">${genre.name}</span>
    `;

    card.addEventListener('click', () => toggleGenre(genre.name, card));
    el.genresContainer.appendChild(card);
  });
}

function toggleGenre(genreName, cardElement) {
  const index = selectedGenres.indexOf(genreName);
  if (index > -1) {
    selectedGenres.splice(index, 1);
    cardElement.classList.remove('selected');
  } else {
    selectedGenres.push(genreName);
    cardElement.classList.add('selected');
  }
}

// ─────────────────────────────────────────
// Recommendation Actions (Fetch & Display)
// ─────────────────────────────────────────
function getFilters() {
  const mediaTypeVal = document.querySelector('input[name="media-type"]:checked').value;
  const ratingVal = parseFloat(el.ratingSlider.value);
  return {
    type_filter: mediaTypeVal,
    min_rating: ratingVal
  };
}

function showState(stateName) {
  el.resultsLoading.classList.add('hidden');
  el.resultsEmpty.classList.add('hidden');
  el.resultsError.classList.add('hidden');
  el.resultsGrid.classList.add('hidden');

  if (stateName === 'loading') {
    el.resultsLoading.classList.remove('hidden');
  } else if (stateName === 'empty') {
    el.resultsEmpty.classList.remove('hidden');
  } else if (stateName === 'error') {
    el.resultsError.classList.remove('hidden');
  } else if (stateName === 'results') {
    el.resultsGrid.classList.remove('hidden');
  }
}

async function fetchMovieRecommendations() {
  addMovieTag(); // catch any remaining text in the box

  if (moviesList.length === 0) {
    alert('Please enter at least one movie you love.');
    return;
  }

  el.loadingText.innerText = geminiApiKey ? 'Consulting CineMatch AI...' : 'Searching Local database...';
  showState('loading');
  showScreen('results');

  const filters = getFilters();
  const headers = { 'Content-Type': 'application/json' };
  if (geminiApiKey) {
    headers['x-gemini-api-key'] = geminiApiKey;
  }

  try {
    const res = await fetch('/api/recommend/movies', {
      method: 'POST',
      headers,
      body: JSON.stringify({
        movies: moviesList,
        ...filters
      })
    });

    if (!res.ok) {
      const errData = await res.json();
      throw new Error(errData.detail || 'Failed to fetch recommendations.');
    }

    const data = await res.json();
    renderRecommendations(data.recs, data.source);
  } catch (err) {
    el.errorMessage.innerText = err.message;
    showState('error');
  }
}

async function fetchGenreRecommendations() {
  if (selectedGenres.length === 0) {
    alert('Please select at least one genre to explore.');
    return;
  }

  el.loadingText.innerText = geminiApiKey ? 'Consulting CineMatch AI...' : 'Searching Local database...';
  showState('loading');
  showScreen('results');

  const filters = getFilters();
  const headers = { 'Content-Type': 'application/json' };
  if (geminiApiKey) {
    headers['x-gemini-api-key'] = geminiApiKey;
  }

  try {
    const res = await fetch('/api/recommend/genres', {
      method: 'POST',
      headers,
      body: JSON.stringify({
        genres: selectedGenres,
        ...filters
      })
    });

    if (!res.ok) {
      const errData = await res.json();
      throw new Error(errData.detail || 'Failed to fetch recommendations.');
    }

    const data = await res.json();
    renderRecommendations(data.recs, data.source);
  } catch (err) {
    el.errorMessage.innerText = err.message;
    showState('error');
  }
}

// Watch URLs helpers
function getPlatformUrl(platform, title) {
  const cleanTitle = encodeURIComponent(title);
  const p = platform.toLowerCase();
  
  if (p.includes('tubi')) {
    return `https://tubitv.com/search/${cleanTitle}`;
  } else if (p.includes('pluto')) {
    return `https://pluto.tv/search`; // Pluto TV utilizes a dynamic SPA; generic redirect is safest
  } else if (p.includes('youtube')) {
    return `https://www.youtube.com/results?search_query=${cleanTitle}+free+movie`;
  } else if (p.includes('plex')) {
    return `https://watch.plex.tv/search?q=${cleanTitle}`;
  } else if (p.includes('roku')) {
    return `https://therokuchannel.roku.com/search/${cleanTitle}`;
  } else if (p.includes('freevee')) {
    return `https://www.amazon.com/s?k=${cleanTitle}+freevee`;
  }
  
  // Generic fallback: search google for streaming
  return `https://www.google.com/search?q=watch+${cleanTitle}+free`;
}

function getPlatformClassAndIcon(platform) {
  const p = platform.toLowerCase();
  if (p.includes('tubi')) {
    return { className: 'tubi', icon: 'play' };
  } else if (p.includes('pluto')) {
    return { className: 'pluto', icon: 'tv' };
  } else if (p.includes('youtube')) {
    return { className: 'youtube', icon: 'video' }; // lucide doesn't have youtube standard, so 'video' works beautifully
  } else if (p.includes('plex')) {
    return { className: 'plex', icon: 'video' };
  }
  return { className: 'generic', icon: 'external-link' };
}

function renderRecommendations(recs, source) {
  el.resultsGrid.innerHTML = '';
  
  if (!recs || recs.length === 0) {
    el.resultsTitle.innerText = 'Recommendations';
    el.resultsCount.innerText = '0 Titles';
    showState('empty');
    return;
  }

  // Update counts and headers
  const sourceLabel = source === 'ai' ? 'AI' : 'Local';
  el.resultsTitle.innerText = `Recommended for You (${sourceLabel})`;
  el.resultsCount.innerText = `${recs.length} Title${recs.length > 1 ? 's' : ''}`;

  recs.forEach(item => {
    const card = document.createElement('div');
    card.className = 'movie-card';

    // Set rating class: >= 8.0 is high (green), <= 6.0 is low (red), default amber
    let ratingClass = '';
    if (item.rating >= 8.0) {
      ratingClass = 'high';
    } else if (item.rating <= 6.0) {
      ratingClass = 'low';
    }

    // Genre tags HTML
    const genreTagsHtml = item.genres
      .map(g => `<span class="genre-tag">${g}</span>`)
      .join('');

    // Watch section HTML
    let watchHtml = '';
    if (item.free_platforms && item.free_platforms.length > 0) {
      const platformButtons = item.free_platforms
        .map(platform => {
          const config = getPlatformClassAndIcon(platform);
          const url = getPlatformUrl(platform, item.title);
          return `
            <a href="${url}" target="_blank" rel="noopener noreferrer" class="watch-btn ${config.className}">
              <i data-lucide="${config.icon}" style="width: 16px; height: 16px;"></i>
              Watch Free on ${platform}
            </a>
          `;
        })
        .join('');
      
      watchHtml = `
        <div class="watch-section">
          <span class="watch-label">Stream Free</span>
          <div class="watch-platforms-list">
            ${platformButtons}
          </div>
        </div>
      `;
    } else {
      watchHtml = `
        <div class="watch-section">
          <span class="watch-label">Stream Free</span>
          <div class="not-free-badge">
            <i data-lucide="lock"></i>
            <span>Not available for free</span>
          </div>
        </div>
      `;
    }

    // Similarity Reason HTML
    const similarityHtml = item.similarity_reason 
      ? `<div class="match-reason"><strong>Match Key:</strong> ${item.similarity_reason}</div>`
      : '';

    card.innerHTML = `
      <div class="movie-poster-placeholder">
        <div class="poster-pattern"></div>
        <div class="poster-content">
          <h4 class="poster-title">${item.title}</h4>
          <div class="poster-meta">
            <span>${item.year}</span>
            <span class="media-badge ${item.type.toLowerCase() === 'movie' ? 'movie' : 'tv'}">${item.type}</span>
          </div>
        </div>
      </div>
      <div class="movie-details">
        <div class="rating-row">
          <div class="rating-pill ${ratingClass}">
            <i data-lucide="star" style="width: 14px; height: 14px; fill: currentColor;"></i>
            <span>${parseFloat(item.rating).toFixed(1)}/10</span>
          </div>
          <div class="genre-tags">
            ${genreTagsHtml}
          </div>
        </div>
        <p class="movie-synopsis">${item.synopsis}</p>
        ${similarityHtml}
        ${watchHtml}
      </div>
    `;

    el.resultsGrid.appendChild(card);
  });

  showState('results');
  
  // Re-run lucide icons creation for elements injected in card
  lucide.createIcons();
}
