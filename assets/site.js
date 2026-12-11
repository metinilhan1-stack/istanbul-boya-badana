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

for (const preview of document.querySelectorAll('[data-gallery-video]')) {
  preview.addEventListener('click', (event) => {
    event.preventDefault();
    const video = document.createElement('video');
    video.controls = true;
    video.playsInline = true;
    video.poster = preview.querySelector('img').src;
    video.src = preview.href;
    video.setAttribute('aria-label', preview.getAttribute('aria-label'));
    preview.replaceWith(video);
    video.focus();
    video.play().catch(() => {});
  });
}

const gallery = document.querySelector('.gallery-grid');
const galleryDialog = document.querySelector('.gallery-dialog');

if (gallery && galleryDialog) {
  const controls = document.querySelector('.gallery-controls');
  const [previous, next] = controls.querySelectorAll('button');
  const firstCard = gallery.firstElementChild;
  const progress = document.querySelector('.gallery-progress span');

  const updateControls = () => {
    const remaining = gallery.scrollWidth - gallery.clientWidth - gallery.scrollLeft;
    controls.hidden = gallery.scrollWidth <= gallery.clientWidth + 1;
    previous.disabled = gallery.scrollLeft <= 1;
    next.disabled = remaining <= 1;
    if (progress) {
      const max = gallery.scrollWidth - gallery.clientWidth;
      progress.style.transform = `scaleX(${max > 0 ? gallery.scrollLeft / max : 0})`;
    }
  };

  if (firstCard?.nextElementSibling) {
    for (const button of [previous, next]) {
      button.addEventListener('click', () => {
        const step = firstCard.nextElementSibling.offsetLeft - firstCard.offsetLeft;
        const behavior = matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth';
        gallery.scrollBy({ left: step * Number(button.dataset.galleryDirection), behavior });
      });
    }
    gallery.addEventListener('scroll', updateControls, { passive: true });
    window.addEventListener('resize', updateControls);
    updateControls();
  }

  const enlargedPhoto = galleryDialog.querySelector('img');
  for (const photo of gallery.querySelectorAll('.gallery-photo')) {
    photo.addEventListener('click', (event) => {
      if (typeof galleryDialog.showModal !== 'function' || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      enlargedPhoto.alt = photo.querySelector('img').alt;
      enlargedPhoto.src = photo.href;
      galleryDialog.showModal();
    });
  }
  galleryDialog.addEventListener('click', (event) => {
    if (event.target === galleryDialog) galleryDialog.close();
  });
}
