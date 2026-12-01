/* Theme state is authoritative: never sample a color mid-transition. */
(()=>{
 const nav=document.getElementById('xz-nav');if(!nav)return;
 const menuRoot=document.getElementById('xz-menu');
 if(menuRoot){
  const deliveryRoot=new URL('../',document.currentScript.src);
  const entries=[
   ['作品总入口/index.html','实验室','五个实验室，自由探索'],
   ['任务一_数据体检/index.html','数据体检室','质量检查与统计口径'],
   ['任务二_百年全景/05_交互总览/index.html','百年全景','届次、性别、项目联动'],
   ['任务三_专题深挖/统一中文入口/index.html','专题深挖','口径、王朝与主场'],
   ['任务四_开放创作/index.html','洛杉矶2028','预测与数据新闻']
  ];
  const heading=document.createElement('h2');
  heading.textContent='探索全部作品';
  menuRoot.classList.remove('formal-entry');
  menuRoot.replaceChildren(heading,...entries.map(([path,label,summary],index)=>{
   const link=document.createElement('a');
   link.href=new URL(path,deliveryRoot).href;
   const number=document.createElement('span'),title=document.createElement('span'),description=document.createElement('small');
   number.className='menu-task-number';
   number.textContent=String(index).padStart(2,'0');
   title.className='menu-task-title';
   title.textContent=label;
   description.textContent=summary;
   link.append(number,title,description);
   return link;
  }));
 }
 const hero=document.querySelector('header.photo-editorial-hero,header.hero,.image-stage,body.host-topic>header,body.legends-topic>header,body.geopolitics-topic>header,body.women-topic>header,body.vanished-topic>header');let pending=false;
 function update(){
  pending=false;const rect=hero?.getBoundingClientRect(),navRect=nav.getBoundingClientRect();
  const sampleY=navRect.top+navRect.height/2,overPhoto=!!rect&&rect.top<=sampleY&&rect.bottom>=sampleY;
  const body=document.body,html=document.documentElement,theme=document.getElementById('xz-theme');
  let dark;
  if(theme)dark=body.classList.contains('xz-dark');
  else{const mode=body.dataset.theme||html.dataset.theme;dark=mode==='dark'||body.classList.contains('dark')||html.classList.contains('dark')||body.classList.contains('xz-dark');}
  const ink=overPhoto||dark?'#f3f4ee':'#16343d';
  nav.style.setProperty('--integrated-nav-ink',ink);
  const menu=document.getElementById('xz-menu');if(menu)menu.style.setProperty('--menu-ink',ink);
  nav.style.setProperty('--integrated-nav-shadow',overPhoto?'0 1px 8px #06151bd9':'none');
 }
 function schedule(){if(!pending){pending=true;requestAnimationFrame(update)}}
 const observer=new MutationObserver(update);
 for(const el of [document.body,document.documentElement])observer.observe(el,{attributes:true,attributeFilter:['class','data-theme']});
 const theme=document.getElementById('xz-theme');if(theme)observer.observe(theme,{attributes:true,attributeFilter:['aria-pressed']});
 addEventListener('scroll',schedule,{passive:true});addEventListener('resize',schedule);addEventListener('pageshow',schedule);update();
})();
/* Keep the shared photographic transition available to every generated page. */
(()=>{const s=document.createElement('script');s.src=new URL('hero-image-fade.js',document.currentScript.src).href;document.body.append(s)})();
