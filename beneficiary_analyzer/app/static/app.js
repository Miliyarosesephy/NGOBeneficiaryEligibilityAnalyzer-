const API_URL = window.location.origin; // Dynamically use current host (supports proxy/docker)

let incomeChartInstance = null;

// Auth Helpers
function getToken() {
  return sessionStorage.getItem('token');
}

function setToken(token, username) {
  sessionStorage.setItem('token', token);
  sessionStorage.setItem('username', username);
}

function clearToken() {
  sessionStorage.removeItem('token');
  sessionStorage.removeItem('username');
}

function getAuthHeaders() {
  const token = getToken();
  return {
    'Content-Type': 'application/json',
    'Authorization': `Bearer ${token}`
  };
}

// Check auth state on load
document.addEventListener('DOMContentLoaded', () => {
  const token = getToken();
  const username = sessionStorage.getItem('username');
  if (token) {
    showApp(username);
    loadDataset();
  } else {
    showLogin();
  }
});

function showLogin() {
  document.getElementById('login-section').style.display = 'block';
  document.getElementById('app-header').style.display = 'none';
  document.getElementById('app-main').style.display = 'none';
}

function showApp(username) {
  document.getElementById('login-section').style.display = 'none';
  document.getElementById('app-header').style.display = 'block';
  document.getElementById('app-main').style.display = 'block';
  document.getElementById('user-display').textContent = username || 'User';
}

// Login Handler
document.getElementById('login-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const usernameInput = document.getElementById('username').value;
  const passwordInput = document.getElementById('password').value;
  const errorDiv = document.getElementById('login-error');
  errorDiv.textContent = '';

  const formData = new URLSearchParams();
  formData.append('username', usernameInput);
  formData.append('password', passwordInput);

  try {
    const resp = await fetch(`${API_URL}/auth/token`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded'
      },
      body: formData
    });

    if (resp.ok) {
      const data = await resp.json();
      setToken(data.access_token, usernameInput);
      showApp(usernameInput);
      loadDataset();
    } else {
      const err = await resp.json();
      errorDiv.textContent = err.detail || 'Incorrect username or password.';
    }
  } catch (err) {
    errorDiv.textContent = `Server connection error: ${err.message}`;
  }
});

// Logout Handler
document.getElementById('logout-btn').addEventListener('click', () => {
  clearToken();
  showLogin();
  if (incomeChartInstance) {
    incomeChartInstance.destroy();
    incomeChartInstance = null;
  }
});

// Tab Navigation
const tabs = document.querySelectorAll('.nav-tab');
tabs.forEach(tab => {
  tab.addEventListener('click', () => {
    tabs.forEach(t => t.classList.remove('active'));
    tab.classList.add('active');

    const targetTab = tab.getAttribute('data-tab');
    document.querySelectorAll('.tab-content').forEach(content => {
      content.classList.remove('active');
    });
    document.getElementById(`tab-${targetTab}`).classList.add('active');
  });
});

// Fetch & Render Dataset
async function loadDataset() {
  try {
    const resp = await fetch(`${API_URL}/beneficiaries/`, {
      headers: getAuthHeaders()
    });

    if (resp.status === 401) {
      clearToken();
      showLogin();
      return;
    }

    if (!resp.ok) {
      throw new Error(`Failed to load data: ${resp.status}`);
    }

    const data = await resp.json();
    renderDashboard(data);
  } catch (err) {
    console.error(err);
  }
}

document.getElementById('load-data').addEventListener('click', loadDataset);

function renderDashboard(data) {
  const total = data.length;
  const eligible = data.filter(r => r.eligibility_status === 'Eligible').length;
  const notEligible = data.filter(r => r.eligibility_status === 'Not Eligible').length;
  const unknown = total - eligible - notEligible;

  // Update Metrics
  document.getElementById('metric-total').textContent = total;
  document.getElementById('metric-eligible').textContent = eligible;
  document.getElementById('metric-not-eligible').textContent = notEligible;
  document.getElementById('metric-unknown').textContent = unknown;

  // Update Table
  const tbody = document.querySelector('#beneficiary-table tbody');
  tbody.innerHTML = '';
  data.forEach(row => {
    const tr = document.createElement('tr');
    tr.innerHTML = `
      <td>${row.id}</td>
      <td>${row.name}</td>
      <td>${row.age}</td>
      <td>$${row.family_income.toLocaleString()}</td>
      <td>${row.family_members}</td>
      <td>${row.employment_status}</td>
      <td>${row.education_level}</td>
      <td>${row.disability_status}</td>
      <td style="color: ${row.eligibility_status === 'Eligible' ? '#00e676' : row.eligibility_status === 'Not Eligible' ? '#ff5252' : '#ffd700'}">${row.eligibility_status}</td>
    `;
    tbody.appendChild(tr);
  });

  // Render Income Chart
  const ctx = document.getElementById('incomeChart').getContext('2d');
  if (incomeChartInstance) {
    incomeChartInstance.destroy();
  }

  // Sort by income for visual aesthetics
  const sortedData = [...data].sort((a, b) => a.family_income - b.family_income);

  incomeChartInstance = new Chart(ctx, {
    type: 'line',
    data: {
      labels: sortedData.map(r => r.name),
      datasets: [{
        label: 'Family Income ($)',
        data: sortedData.map(r => r.family_income),
        borderColor: '#00f2fe',
        backgroundColor: 'rgba(0, 242, 254, 0.15)',
        borderWidth: 2,
        fill: true,
        tension: 0.3
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        y: {
          grid: { color: 'rgba(255,255,255,0.05)' },
          ticks: { color: '#a0aec0' }
        },
        x: {
          grid: { display: false },
          ticks: { color: '#a0aec0' }
        }
      },
      plugins: {
        legend: { labels: { color: '#e2e8f0' } }
      }
    }
  });
}

// Train model
document.getElementById('train-btn').addEventListener('click', async () => {
  const model = document.getElementById('model-type').value;
  const consoleOut = document.getElementById('train-result');
  consoleOut.textContent = 'Processing dataset and optimizing parameters... Please wait.';

  try {
    const resp = await fetch(`${API_URL}/train/`, {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify({ model_type: model })
    });

    if (resp.status === 401) {
      clearToken();
      showLogin();
      return;
    }

    const result = await resp.json();
    consoleOut.textContent = JSON.stringify(result, null, 2);
    loadDataset(); // Reload dataset if changes occurred
  } catch (err) {
    consoleOut.textContent = `Training failed: ${err.message}`;
  }
});

// Predict Form Submission
document.getElementById('predict-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const form = e.target;
  const payload = {
    age: Number(form.age.value),
    family_income: Number(form.family_income.value),
    family_members: Number(form.family_members.value),
    employment_status: form.employment_status.value,
    education_level: form.education_level.value,
    disability_status: form.disability_status.value,
  };

  const outcomeWrapper = document.getElementById('prediction-outcome-wrapper');
  const outcomeCard = document.getElementById('predict-result-card');

  try {
    const resp = await fetch(`${API_URL}/predict/`, {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify(payload)
    });

    if (resp.status === 401) {
      clearToken();
      showLogin();
      return;
    }

    const data = await resp.json();
    const isEligible = data.prediction === 'Eligible';
    const confText = (data.confidence * 100).toFixed(1);

    outcomeWrapper.style.display = 'block';
    outcomeCard.className = `predict-outcome-card ${isEligible ? 'outcome-eligible' : 'outcome-ineligible'}`;
    outcomeCard.innerHTML = `
      <h2>${isEligible ? '🎉 CANDIDATE IS ELIGIBLE' : '❌ CANDIDATE NOT ELIGIBLE'}</h2>
      <p style="font-size: 1.15rem; margin-top: 0.5rem; color: #ffffff;">Confidence Probability: <b>${isEligible ? confText : (100 - confText).toFixed(1)}%</b></p>
    `;
  } catch (err) {
    outcomeWrapper.style.display = 'block';
    outcomeCard.className = 'predict-outcome-card outcome-ineligible';
    outcomeCard.innerHTML = `<h2>Prediction Failed</h2><p style="color: #ff5252;">${err.message}</p>`;
  }
});
