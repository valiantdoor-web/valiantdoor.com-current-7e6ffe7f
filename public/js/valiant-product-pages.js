/* Accessible disclosure navigation for the standalone product-page template. */
(() => {
  'use strict';

  function initializeProductPage() {
    const button = document.getElementById('menu-btn');
    const navigation = document.getElementById('mobile-nav');

    if (button && navigation && !button.dataset.productMenuReady) {
      button.dataset.productMenuReady = 'true';
      button.setAttribute('aria-expanded', 'false');
      button.setAttribute('aria-controls', navigation.id);
      navigation.classList.remove('open');

      function closeMenu(returnFocus) {
        const wasOpen = navigation.classList.contains('open');
        navigation.classList.remove('open');
        button.setAttribute('aria-expanded', 'false');
        if (returnFocus && wasOpen) button.focus();
      }

      button.addEventListener('click', () => {
        const isOpen = navigation.classList.toggle('open');
        button.setAttribute('aria-expanded', String(isOpen));
      });

      navigation.addEventListener('click', event => {
        if (event.target instanceof Element && event.target.closest('a')) {
          closeMenu(false);
        }
      });

      document.addEventListener('keydown', event => {
        if (event.key === 'Escape' && navigation.classList.contains('open')) {
          event.preventDefault();
          closeMenu(true);
        }
      });

      document.addEventListener('click', event => {
        if (!navigation.contains(event.target) && !button.contains(event.target)) {
          closeMenu(false);
        }
      });

      document.addEventListener('focusin', event => {
        if (!navigation.contains(event.target) && !button.contains(event.target)) {
          closeMenu(false);
        }
      });
    }

    document.querySelectorAll('.trust-brand-img').forEach(image => {
      function showFallback() {
        if (image.dataset.failed) return;
        image.dataset.failed = 'true';
        image.classList.add('logo-unavailable');
        const seal = image.closest('.trust-seal');
        if (seal) seal.classList.add('logo-unavailable');
        const container = image.closest('.trust-brand');
        if (!container || container.querySelector('.brand-name, .logo-fallback-label')) return;
        const label = document.createElement('span');
        label.className = 'logo-fallback-label';
        label.textContent = image.classList.contains('nextdoor-brand-image') ? 'Nextdoor' : image.alt;
        container.appendChild(label);
      }
      image.addEventListener('error', showFallback, { once: true });
      if (image.complete && image.naturalWidth === 0) showFallback();
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initializeProductPage, { once: true });
  } else {
    initializeProductPage();
  }
})();
