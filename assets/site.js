const form = document.querySelector('#kesif-formu');

if (form) {
  const service = form.elements.hizmet;

  for (const link of document.querySelectorAll('[data-service]')) {
    link.addEventListener('click', () => {
      service.value = link.dataset.service;
    });
  }

  for (const link of document.querySelectorAll('[data-district]')) {
    link.addEventListener('click', () => {
      form.elements.ilce.value = link.dataset.district;
      form.elements.ilce.setCustomValidity('');
    });
  }

  form.addEventListener('submit', (event) => {
    event.preventDefault();

    const fields = new FormData(form);
    const district = fields.get('ilce').trim();

    if (!district) {
      const input = form.elements.ilce;
      input.setCustomValidity('Lütfen ilçenizi yazın.');
      input.reportValidity();
      input.addEventListener('input', () => input.setCustomValidity(''), { once: true });
      return;
    }

    const notes = fields.get('not').trim();
    const message = [
      'Merhaba Emrah Bey, ücretsiz keşif talep ediyorum.',
      `İlçe: ${district}`,
      `Hizmet: ${fields.get('hizmet')}`,
      notes && `İşin detayları: ${notes}`,
    ].filter(Boolean).join('\n');

    const url = new URL(form.action);
    url.searchParams.set('text', message);
    window.location.assign(url);
  });
}

const menuToggle = document.querySelector('.menu-toggle');
const mainMenu = document.querySelector('#ana-menu');

if (menuToggle && mainMenu) {
  menuToggle.hidden = false;

  menuToggle.addEventListener('click', () => {
    const expanded = menuToggle.getAttribute('aria-expanded') === 'true';
    menuToggle.setAttribute('aria-expanded', String(!expanded));
  });

  for (const link of mainMenu.querySelectorAll('a')) {
    link.addEventListener('click', () => {
      menuToggle.setAttribute('aria-expanded', 'false');
    });
  }

  menuToggle.closest('header').addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && menuToggle.getAttribute('aria-expanded') === 'true') {
      menuToggle.setAttribute('aria-expanded', 'false');
      menuToggle.focus();
    }
  });
}
