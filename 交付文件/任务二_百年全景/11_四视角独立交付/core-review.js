(() => {
  const main = document.querySelector('.core-review');
  const nav = main.querySelector('.core-view-nav');
  const links = [...nav.querySelectorAll('a[href^="#"]')];
  const sections = links.map(link => document.getElementById(link.hash.slice(1)));
  const dialog = document.getElementById('core-figure-dialog');
  const siteNav = document.getElementById('xz-nav');
  const syncNavSize = () => {
    if (siteNav) main.style.setProperty('--core-nav-top',siteNav.getBoundingClientRect().bottom+'px');
    main.style.setProperty('--core-view-height',nav.getBoundingClientRect().height+'px');
    schedule();
  };
  let pending = false;
  function currentChapter() {
    pending = false;
    const threshold = Math.max(nav.getBoundingClientRect().bottom + 25, parseFloat(getComputedStyle(sections[0]).scrollMarginTop) + 4);
    let active = 0;
    sections.forEach((section,index) => {
      if (section.getBoundingClientRect().top <= threshold) active = index;
    });
    links.forEach((link,index) => {
      if (index === active) link.setAttribute('aria-current','location');
      else link.removeAttribute('aria-current');
    });
  }
  const schedule = () => {
    if (pending) return;
    pending = true;
    setTimeout(currentChapter,32);
  };
  addEventListener('scroll',schedule,{passive:true});
  addEventListener('resize',schedule,{passive:true});
  addEventListener('hashchange',schedule);
  addEventListener('load',schedule);
  syncNavSize();
  const navigationResize = new ResizeObserver(syncNavSize);
  navigationResize.observe(nav);
  if (siteNav) navigationResize.observe(siteNav);
  currentChapter();
  if (!dialog.showModal) return;

  const image = dialog.querySelector('img');
  const caption = dialog.querySelector('figcaption');
  const counter = dialog.querySelector('[data-figure-count]');
  const original = dialog.querySelector('[data-original]');
  const prev = dialog.querySelector('[data-prev]');
  const next = dialog.querySelector('[data-next]');
  let pictures = [], index = 0, opener;

  const figureLinks = section => [...section.querySelectorAll('figure > a')].filter(a => a.querySelector('img'));
  function show() {
    const anchor = pictures[index];
    const thumb = anchor.querySelector('img');
    image.src = anchor.href;
    image.alt = thumb.alt;
    caption.textContent = anchor.closest('figure').querySelector('figcaption')?.textContent || thumb.alt;
    counter.textContent = `${index+1} / ${pictures.length}`;
    original.href = anchor.href;
    prev.disabled = index === 0;
    next.disabled = index === pictures.length-1;
    dialog.querySelector('.core-figure-frame').scrollTop = 0;
  }
  function move(offset) {
    const i = index+offset;
    if (i<0 || i>=pictures.length) return;
    index = i;
    show();
    if (document.activeElement.disabled) (offset>0 ? prev : next).focus();
  }
  main.addEventListener('click', event => {
    const anchor = event.target.closest('figure > a');
    if (!anchor?.querySelector('img') || event.button!==0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    const section = anchor.closest('section[id^="view-"]');
    if (!section) return;
    event.preventDefault();
    opener = anchor;
    pictures = figureLinks(section);
    index = pictures.indexOf(anchor);
    show();
    dialog.showModal();
  });
  prev.addEventListener('click',() => move(-1));
  next.addEventListener('click',() => move(1));
  dialog.addEventListener('keydown',event => {
    if (!['ArrowLeft','ArrowRight'].includes(event.key)) return;
    event.preventDefault();
    move(event.key==='ArrowLeft'?-1:1);
  });
  dialog.addEventListener('click',event => { if(event.target===dialog) dialog.close(); });
  dialog.addEventListener('close',() => opener?.focus({preventScroll:true}));
})();
