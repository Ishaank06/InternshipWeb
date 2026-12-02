/**
 * SkillLink — Academia-Industry Collaboration Portal
 * Theme JavaScript: Sticky Navbar, Dark Mode, Role Tabs, Password Toggles & Form UX
 */

document.addEventListener('DOMContentLoaded', () => {
  initThemeToggle();
  initNavbarScroll();
  initRoleHowItWorksLinks();
  initPasswordToggles();
  initAlertAutoDismiss();
  initAnimatedCounters();
  initSubmitButtonLoading();
});

/**
 * Light / Dark Mode Theme Toggle (syncs Bootstrap data-bs-theme + data-theme on both desktop & mobile buttons)
 */
function initThemeToggle() {
  const root = document.documentElement;
  const saved = localStorage.getItem('skilllink-theme');
  if (saved === 'dark') {
    root.setAttribute('data-theme', 'dark');
    root.setAttribute('data-bs-theme', 'dark');
  } else {
    root.removeAttribute('data-theme');
    root.removeAttribute('data-bs-theme');
  }

  const toggleBtns = [
    document.getElementById('themeToggleBtn'),
    document.getElementById('themeToggleBtnMobile'),
  ].filter(Boolean);

  if (toggleBtns.length === 0) return;

  const updateIcons = () => {
    const isDark = root.getAttribute('data-theme') === 'dark';
    const iconHtml = isDark
      ? '<i class="bi bi-sun" aria-hidden="true"></i>'
      : '<i class="bi bi-moon" aria-hidden="true"></i>';
    const label = isDark ? 'Switch to light mode' : 'Switch to dark mode';

    toggleBtns.forEach((btn) => {
      btn.innerHTML = iconHtml;
      btn.setAttribute('aria-label', label);
      btn.setAttribute('title', label);
    });
  };

  const toggleTheme = () => {
    const isDark = root.getAttribute('data-theme') === 'dark';
    if (isDark) {
      root.removeAttribute('data-theme');
      root.removeAttribute('data-bs-theme');
      localStorage.setItem('skilllink-theme', 'light');
    } else {
      root.setAttribute('data-theme', 'dark');
      root.setAttribute('data-bs-theme', 'dark');
      localStorage.setItem('skilllink-theme', 'dark');
    }
    updateIcons();
    window.dispatchEvent(new CustomEvent('skilllink-theme-changed', { detail: { dark: !isDark } }));
  };

  updateIcons();
  toggleBtns.forEach((btn) => btn.addEventListener('click', toggleTheme));
}

/**
 * Sticky navbar subtle elevation on scroll
 */
function initNavbarScroll() {
  const navbar = document.querySelector('.saas-navbar');
  if (!navbar) return;

  const handleScroll = () => {
    if (window.scrollY > 8) {
      navbar.classList.add('scrolled');
    } else {
      navbar.classList.remove('scrolled');
    }
  };

  window.addEventListener('scroll', handleScroll, { passive: true });
  handleScroll();
}

/**
 * Activate matching "How It Works" role tab when navigating from navbar anchors
 */
function initRoleHowItWorksLinks() {
  const activateTabFromHash = () => {
    const hash = window.location.hash;
    const map = {
      '#for-students': '#tab-student-btn',
      '#for-industry': '#tab-company-btn',
      '#for-colleges': '#tab-tpo-btn',
      '#for-faculty': '#tab-faculty-btn',
    };
    const btnSelector = map[hash];
    if (btnSelector) {
      const tabBtn = document.querySelector(btnSelector);
      if (tabBtn && window.bootstrap) {
        new bootstrap.Tab(tabBtn).show();
      }
      const section = document.getElementById('how-it-works');
      if (section) {
        section.scrollIntoView({ behavior: 'smooth' });
      }
    }
  };

  activateTabFromHash();
  window.addEventListener('hashchange', activateTabFromHash);
}

/**
 * Password Visibility Toggle (safe padding so typed chars never hit icon)
 */
function initPasswordToggles() {
  const passwordInputs = document.querySelectorAll('input[type="password"]');
  passwordInputs.forEach((input) => {
    const parent = input.parentElement;
    if (parent && !parent.querySelector('.password-toggle-btn')) {
      parent.classList.add('password-field-wrapper');
      input.style.paddingRight = '38px';

      const toggleBtn = document.createElement('button');
      toggleBtn.type = 'button';
      toggleBtn.className = 'password-toggle-btn';
      toggleBtn.setAttribute('aria-label', 'Toggle password visibility');
      toggleBtn.innerHTML = '<i class="bi bi-eye" aria-hidden="true"></i>';

      toggleBtn.addEventListener('click', () => {
        if (input.type === 'password') {
          input.type = 'text';
          toggleBtn.innerHTML = '<i class="bi bi-eye-slash" aria-hidden="true"></i>';
        } else {
          input.type = 'password';
          toggleBtn.innerHTML = '<i class="bi bi-eye" aria-hidden="true"></i>';
        }
      });

      parent.appendChild(toggleBtn);
    }
  });
}

/**
 * Auto-dismiss transient alerts cleanly
 */
function initAlertAutoDismiss() {
  const alerts = document.querySelectorAll('.alert:not(.alert-permanent)');
  alerts.forEach((alert) => {
    setTimeout(() => {
      alert.style.transition = 'opacity 250ms ease, transform 250ms ease';
      alert.style.opacity = '0';
      alert.style.transform = 'translateY(-4px)';
      setTimeout(() => alert.remove(), 260);
    }, 5500);
  });
}

/**
 * Subtle Number Counter under 300ms
 */
function initAnimatedCounters() {
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    return;
  }

  const counters = document.querySelectorAll('.stat-number[data-count]');
  counters.forEach((counter) => {
    const target = parseFloat(counter.getAttribute('data-count'));
    const isPercentage = counter.getAttribute('data-is-pct') === 'true';
    if (isNaN(target)) return;

    const duration = 280;
    const startTime = performance.now();

    function updateCounter(currentTime) {
      const elapsed = currentTime - startTime;
      const progress = Math.min(elapsed / duration, 1);
      const currentVal = Math.floor(progress * target);
      counter.textContent = currentVal + (isPercentage ? '%' : '');

      if (progress < 1) {
        requestAnimationFrame(updateCounter);
      } else {
        counter.textContent = target + (isPercentage ? '%' : '');
      }
    }

    requestAnimationFrame(updateCounter);
  });
}

/**
 * Submit Button Loading Feedback (POST forms only, targets exact e.submitter, restores on back navigation)
 */
function initSubmitButtonLoading() {
  const forms = document.querySelectorAll('form:not(.no-spin)');
  forms.forEach((form) => {
    form.addEventListener('submit', (e) => {
      if ((form.getAttribute('method') || 'get').toLowerCase() !== 'post') {
        return;
      }

      const submitBtn = e.submitter || form.querySelector('button[type="submit"]:not(.no-spin)');
      if (!submitBtn || submitBtn.classList.contains('no-spin') || submitBtn.disabled) {
        return;
      }

      if (!submitBtn.dataset.originalHtml) {
        submitBtn.dataset.originalHtml = submitBtn.innerHTML;
      }

      // Defer visual lock by one tick so named submitters (e.g. demo_user, action) serialize in POST payload
      setTimeout(() => {
        submitBtn.style.pointerEvents = 'none';
        submitBtn.style.opacity = '0.85';
        submitBtn.setAttribute('aria-busy', 'true');
        submitBtn.innerHTML = `<span class="spinner-border spinner-border-sm me-1" role="status" aria-hidden="true"></span> Working...`;
      }, 0);
    });
  });

  // Restore buttons if restored from bfcache (browser Back button)
  window.addEventListener('pageshow', (e) => {
    if (e.persisted) {
      document.querySelectorAll('button[data-original-html]').forEach((btn) => {
        btn.innerHTML = btn.dataset.originalHtml;
        btn.style.pointerEvents = '';
        btn.style.opacity = '';
        btn.removeAttribute('aria-busy');
      });
    }
  });
}
