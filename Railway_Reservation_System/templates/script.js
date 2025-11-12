// ✅ Backend base URL (Your Flask app)
const BASE_URL = "http://127.0.0.1:5000";

// ✅ Elements
const authModal = document.getElementById('auth-modal');
const servicesLink = document.getElementById('services-link');
const signinBtn = document.getElementById('signin-btn');
const signupBtn = document.getElementById('signup-btn');
const closeModal = document.getElementById('close-modal');

// ✅ Checks login
function isSignedIn() {
  return sessionStorage.getItem('signedIn') === '1';
}

// ✅ Open Login / Signup Modal
function openModal(showSignup = false) {
  authModal.style.display = 'flex';
  document.getElementById('signin-form').style.display = showSignup ? 'none' : 'block';
  document.getElementById('signup-form').style.display = showSignup ? 'block' : 'none';
  authModal.setAttribute('aria-hidden', 'false');
}

// ✅ Close Modal
function closeAuth() {
  authModal.style.display = 'none';
  authModal.setAttribute('aria-hidden', 'true');
}

// ✅ Update Navbar UI
function updateNavbar() {
  if (isSignedIn()) {
    signinBtn.textContent = 'Signed In ✅';
    signupBtn.style.display = 'none';
  } else {
    signinBtn.textContent = 'Sign in';
    signupBtn.style.display = 'inline-block';
  }
}
updateNavbar();

// ✅ Services Page Redirect
servicesLink.addEventListener('click', (e) => {
  if (!isSignedIn()) {
    e.preventDefault();
    openModal(false);
  } else {
    location.href = 'services.html';
  }
});

signinBtn.addEventListener('click', () => openModal(false));
signupBtn.addEventListener('click', () => openModal(true));
closeModal.addEventListener('click', closeAuth);

// ✅ Switch Between Forms
document.getElementById('switch-to-signup').addEventListener('click', () => openModal(true));
document.getElementById('switch-to-signin').addEventListener('click', () => openModal(false));


// ✅ LOGIN HANDLER
document.getElementById('signin-form').addEventListener('submit', async (ev) => {
  ev.preventDefault();

  const email = document.getElementById('signin-email').value;
  const password = document.getElementById('signin-password').value;

  try {
    const res = await fetch(`${BASE_URL}/login`, {
      method: 'POST',
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password }),
      credentials: "include"
    });

    const data = await res.json();

    if (data.success) {
      alert("Login successful!");
      sessionStorage.setItem("signedIn", "1");
      closeAuth();
      updateNavbar();
      window.location.href = "services.html";
    } else {
      alert(data.message || "Invalid email or password");
    }
  } catch (error) {
    alert("Server connection failed!");
    console.error(error);
  }
});


// ✅ SIGNUP HANDLER
document.getElementById('signup-form').addEventListener('submit', async (ev) => {
  ev.preventDefault();

  const name = document.getElementById('signup-name').value;
  const email = document.getElementById('signup-email').value;
  const password = document.getElementById('signup-password').value;

  try {
    const res = await fetch(`${BASE_URL}/signup`, {
      method: 'POST',
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, email, password }),
      credentials: "include"
    });

    const data = await res.json();

    if (data.success) {
      alert("Account created!");
      sessionStorage.setItem("signedIn", "1");
      closeAuth();
      updateNavbar();
      window.location.href = "services.html";
    } else {
      alert(data.message || "Signup failed");
    }
  } catch (err) {
    alert("Server not responding!");
    console.error(err);
  }
});


// ✅ Close modal on outside click
authModal.addEventListener('click', (ev) => {
  if (ev.target === authModal) closeAuth();
});
