(() => {
  const filters = document.querySelector('.filters');
  if (!filters) return;
  const search = document.querySelector('#post-search'), topic = document.querySelector('#post-topic');
  const cards = [...document.querySelectorAll('#post-list .post-card')];
  const count = document.querySelector('#post-count'), empty = document.querySelector('#no-results');
  function filter() {
    const words = search.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
    let shown = 0;
    for (const card of cards) {
      const match = (!topic.value || card.dataset.topic === topic.value) && words.every(word => card.dataset.search.toLowerCase().includes(word));
      card.hidden = !match;
      if (match) shown++;
    }
    count.textContent = shown + (shown === 1 ? ' article' : ' articles');
    empty.hidden = shown !== 0;
  }
  filters.hidden = false;
  search.addEventListener('input', filter);
  topic.addEventListener('change', filter);
})();
