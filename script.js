const progress = document.querySelector('.reading-progress span');
const reveals = document.querySelectorAll('.reveal');
const shareButton = document.querySelector('.share-button');
const toast = document.querySelector('.toast');
const heartButton = document.querySelector('.heart-button');
const heartCount = document.querySelector('.heart-count');

const updateProgress = () => {
  const available = document.documentElement.scrollHeight - window.innerHeight;
  const percent = available > 0 ? (window.scrollY / available) * 100 : 0;
  progress.style.width = `${Math.min(percent, 100)}%`;
};

const revealObserver = new IntersectionObserver(
  (entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add('visible');
        revealObserver.unobserve(entry.target);
      }
    });
  },
  { threshold: 0.14 }
);

reveals.forEach((element) => revealObserver.observe(element));
window.addEventListener('scroll', updateProgress, { passive: true });
updateProgress();

const showToast = (message) => {
  toast.textContent = message;
  toast.classList.add('show');
  window.setTimeout(() => toast.classList.remove('show'), 1800);
};

if (shareButton) {
  shareButton.addEventListener('click', async () => {
    const shareData = {
      title: '동그라미의 하루 — Ep. 01',
      text: '오늘도 여기까지 잘 왔다! 짧고 다정한 4컷 그림일기',
      url: window.location.href,
    };

    try {
      if (navigator.share) {
        await navigator.share(shareData);
      } else {
        await navigator.clipboard.writeText(window.location.href);
        showToast('링크를 복사했어요!');
      }
    } catch (error) {
      if (error.name !== 'AbortError') showToast('주소창의 링크를 복사해 주세요.');
    }
  });
}

if (heartButton && heartCount) {
  const wasLiked = localStorage.getItem('circle-comic-liked') === 'yes';
  if (wasLiked) {
    heartButton.setAttribute('aria-pressed', 'true');
    heartCount.textContent = '29';
  }

  heartButton.addEventListener('click', () => {
    const liked = heartButton.getAttribute('aria-pressed') === 'true';
    heartButton.setAttribute('aria-pressed', String(!liked));
    heartCount.textContent = liked ? '28' : '29';
    localStorage.setItem('circle-comic-liked', liked ? 'no' : 'yes');
  });
}
