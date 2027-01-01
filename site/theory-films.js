// 음성의 실제 재생 시각이 장면·필기·자막의 공통 기준이다.
const TheoryFilms = (() => {
  const clock = t => Math.floor(t / 60) + ':' + String(Math.floor(t % 60)).padStart(2, '0');
  const num = n => String(n).padStart(2, '0');
  const index = sid => '#th/' + sid + '/films';
  const link = (sid, item) => index(sid) + '/' + item.id;
  const group = n => +n <= 4 ? 'C' : +n <= 8 ? 'Java' : +n <= 10 ? 'Python' :
    +n === 11 ? 'SQL' : +n <= 14 ? '계산' : '설계';
  const icon = d => `<svg aria-hidden="true" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linejoin="round" stroke-linecap="round"><path d="${d}"/></svg>`;
  const play = icon('M6 4L20 12L6 20Z'), pause = icon('M8 5V19M16 5V19');
  const full = icon('M4 9V4H9M15 4H20V9M20 15V20H15M9 20H4V15');
  const volume = icon('M3 9H7L12 5V19L7 15H3ZM16 8Q20 12 16 16M19 5Q25 12 19 19');
  const mute = icon('M3 9H7L12 5V19L7 15H3ZM16 10L21 15M21 10L16 15');
  let current;
  function stop() {
    current?.destroy();
    current = null;
  }
  window.addEventListener('pagehide', () => current?.audio.pause());
  function library(sid, films) {
    return `<div class="fl-list">${films.map(f => `<a href="${link(sid, f)}">
      <i>${f.id}</i><span><small>${group(f.id)}</small><b>${esc(f.title)}</b></span>
      <time>${clock(f.seconds)}</time>${play}</a>`).join('')}</div>`;
  }
  function button(id, label, glyph) {
    return `<button type="button" class="fl-${id}" title="${label}" aria-label="${label}">${glyph}</button>`;
  }
  function markup(f, design) {
    const chapters = f.steps.filter((s,i) => s.phase !== f.steps[i-1]?.phase);
    return `<section class="fl-player" aria-label="풀이 영상" tabindex="0">
      <div class="fl-page">
        <div class="fl-heading"><b class="fl-phase"></b><strong></strong><small></small></div>
        <div class="fl-board">
          <div class="fl-question"><div class="fl-ask">${esc(f.ask)}</div>
          <div class="fl-source ${design ? 'fl-prose' : ''}">${f.source.map((line,i) =>
            `<div><i>${num(i+1)}</i><span>${esc(line)}</span></div>`).join('')}</div></div>
          <div class="fl-work"><div class="fl-state"></div><div class="fl-note"></div></div>
        </div>
        <div class="fl-caption"></div>
      </div>
      <div class="fl-controls">
        <input class="fl-seek" type="range" min="0" step="0.01" max="${f.seconds}" value="0" aria-label="재생 위치">
        <div class="fl-bar">
          ${button('prev','이전 장면',icon('M6 5V19M19 5L9 12L19 19Z'))}
          ${button('toggle','재생',play)}
          ${button('next','다음 장면',icon('M18 5V19M5 5L15 12L5 19Z'))}
          <time></time><span></span>
          ${button('sound','음소거',volume)}
          <select aria-label="재생 속도">${[0.75,1,1.25,1.5,1.75,2].map(r=>`<option value="${r}" ${r===1?'selected':''}>${r}×</option>`).join('')}</select>
          ${button('full','화면 확대',full)}
        </div>
        <div class="fl-msg" role="status"></div>
      </div>
    </section>
    <nav class="fl-sections" aria-label="풀이 구간">${chapters.map(s=>`<button type="button" data-time="${s.at}"><small>${clock(s.at)}</small>${esc(s.phase)}</button>`).join('')}</nav>
    <details class="fl-answer"><summary>${design?'전체 제출 답안':'정답'} 보기</summary><pre>${esc(f.answer)}</pre></details>`;
  }
  function diagram(edges) {
    return `<div class="fl-erd">${edges.map(([a,b,fk])=>`<div><b>${esc(a)}</b><span><em>1</em><em>N</em><small>${esc(fk)}</small></span><b>${esc(b)}</b></div>`).join('')}</div>`;
  }
  function drawing(s) {
    if (s.bars) {
      const colors = [...new Set(s.bars.map(([name])=>name))];
      const end = s.bars.at(-1)[2];
      return `<div class="fl-track" aria-label="간트 차트">${s.bars.map(([name,a,b])=>
        `<span style="width:${(b-a)*100/end}%;--tone:var(--tone-${colors.indexOf(name)})"><i>${a}</i><b>${esc(name)}</b></span>`).join('')}<i>${end}</i></div>`;
    }
    if (s.chains) return s.chains.map((chain,i)=>`<div class="fl-chain">
      ${s.labels?`<small>${esc(s.labels[i])} →</small>`:''}
      ${chain.map(([name,val,on])=>`<b class="${on?'focus':''}">${esc(name)}<em>${esc(val)}</em></b>→`).join('')}<small>NULL</small></div>`).join('');
    if (s.slots) return `<div class="fl-slots">${s.slots.map(([v,p],i)=>`<div><small>[${i}]</small><b class="${p?'focus':''}">${esc(v)}</b><em>${p?'↑ '+esc(p):''}</em></div>`).join('')}</div>`;
    return '';
  }
  function grid(s, old) {
    return `<table>${s.grid.map((row,i) => `<tr>${row.map((v,j) => {
      const tag = i ? 'td':'th', t = String(v), hot = t.startsWith('*');
      const changed = i && old && old.grid[0].length === row.length && old.grid[i]?.[j] !== v;
      return `<${tag} class="${hot?'hot':changed?'diff':''}">${esc(hot?t.slice(1):t)}</${tag}>`;
    }).join('')}</tr>`).join('')}</table>`;
  }
  function fit(el, min) {
    el.style.fontSize = '';
    let size = parseFloat(getComputedStyle(el).fontSize);
    while (size>min && (el.scrollWidth>el.clientWidth+1 || el.scrollHeight>el.clientHeight+1)) {
      size = Math.max(min, size-0.5);
      el.style.fontSize = size+'px';
    }
  }

  function mount(root, f, blob, design, key) {
    root.innerHTML = markup(f,design);
    const get = k => root.querySelector('.fl-'+k), frame = get('player'), range = get('seek');
    const audio = new Audio(), url = URL.createObjectURL(blob);
    const src = get('source'), work = get('state'), note = get('note');
    const headings = [...root.querySelectorAll('[data-time]')];
    const abort = new AbortController();
    let scene = -1, painted = -1, raf = 0, lastTime = '';
    const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const compact = matchMedia('(max-width: 760px)');
    function align() {
      if (compact.matches && !frame.classList.contains('fl-wide'))
        frame.scrollIntoView({block:'start',behavior:'instant'});
    }
    function tick() {
      draw(audio.currentTime);
      if (!audio.paused) raf=requestAnimationFrame(tick);
    }
    function layout() {
      if (!root.isConnected) return;
      fit(src, 12);
      fit(work, 12);
      const row = src.querySelector('.on');
      if (row && src.scrollHeight>src.clientHeight) {
        src.scrollTop = row.offsetTop - (src.clientHeight-row.offsetHeight)/2;
      }
    }
    function draw(t) {
      const i = Math.max(0, f.steps.findLastIndex(s => s.at <= t + 0.005));
      const s = f.steps[i];
      if (scene !== i) {
        const old = scene===i-1 ? f.steps[scene] : null;
        scene=i;
        get('phase').textContent=s.phase;
        root.querySelector('.fl-heading strong').textContent=s.title;
        root.querySelector('.fl-heading small').textContent=num(i+1)+' / '+f.steps.length;
        [...src.children].forEach((line,j) => line.classList.toggle('on', s.lines.includes(j+1)));
        work.innerHTML = s.edges ? diagram(s.edges) : grid(s,old)+drawing(s);
        note.classList.toggle('fl-write', !!s.write && !s.edges);
        note.textContent = s.write && !s.edges ? s.write : s.note;
        get('caption').textContent=s.say;
        const active = headings.filter(b=>+b.dataset.time<=s.at).at(-1);
        headings.forEach(b=>b.setAttribute('aria-current',String(b===active)));
        get('prev').disabled=!i;
        get('next').disabled=i===f.steps.length-1;
        layout();
        painted = -1;
      }
      const span = (f.steps[i+1]?.at || f.seconds)-s.at;
      const p = audio.paused || reduced ? 1 : (t-s.at)/span;
      // 한 장면 안에서도 지문 표시 → 표의 변화 → 핵심 식 순으로 쓴다.
      const progress = Math.min(1,Math.max(0,p*5));
      frame.style.setProperty('--sweep',progress*100+'%');
      work.style.setProperty('--trace',Math.min(100,Math.max(0,(p-.14)*330))+'%');
      const cells = work.querySelectorAll('.hot,.diff,.fl-erd>div:last-child');
      const stage = p < .12 ? -1 : Math.min(cells.length, Math.floor((p-.12)*2.8*cells.length));
      if (painted!==stage) {
        cells.forEach((c,j)=>c.classList.toggle('ink',j<=stage));
        painted=stage;
      }
      const reveal=Math.min(1,Math.max(0,(p-.43)*2.65));
      if (s.write && !s.edges) {
        // 답안을 한 줄씩 적되 최종 크기는 미리 잡아 둔다.
        const rows=s.write.split('\n').length;
        const y=Math.floor(reveal*rows)/rows*100, x=reveal*rows%1*100;
        note.style.clipPath='polygon(0 0,100% 0,100% '+y+'%,'+x+'% '+y+'%,'+x+'% '+(y+100/rows)+'%,0 '+(y+100/rows)+'%)';
      } else note.style.clipPath='inset(0 '+(1-reveal)*100+'% 0 0)';
      range.value=t;
      range.style.setProperty('--played',100*t/f.seconds+'%');
      const time=clock(t)+' / '+clock(f.seconds);
      if (time!==lastTime) {
        lastTime=time;
        range.setAttribute('aria-valuetext',time);
        root.querySelector('time').textContent=time;
      }
    }
    function label(k,text,svg) {
      const b=get(k);
      b.innerHTML=svg;
      b.title=text;
      b.setAttribute('aria-label',text);
    }
    function jump(t) {
      audio.currentTime = Math.min(f.seconds,Math.max(0,t));
      draw(audio.currentTime);
    }
    function toggle() {
      if (!audio.paused) return audio.pause();
      if (audio.ended || audio.currentTime>=f.seconds-.05) jump(0);
      get('msg').textContent='';
      audio.play().catch(err=>{
        if (!abort.signal.aborted && err.name!=='AbortError') get('msg').textContent='재생할 수 없어요. 브라우저의 오디오 설정을 확인해 주세요.';
      });
    }
    root.querySelector('.fl-answer').ontoggle=e=>{ if(e.target.open) audio.pause(); };
    range.oninput=()=>jump(+range.value);
    get('toggle').onclick=toggle;
    get('prev').onclick=()=>jump(f.steps[Math.max(0,scene-1)].at);
    get('next').onclick=()=>jump(f.steps[Math.min(scene+1,f.steps.length-1)].at);
    get('sound').onclick=()=>{
      audio.muted=!audio.muted;
      label('sound',audio.muted?'소리 켜기':'음소거',audio.muted?mute:volume);
    };
    root.querySelector('select').onchange=e=>audio.playbackRate=+e.target.value;
    headings.forEach(b=>b.onclick=()=>{jump(+b.dataset.time); align();});
    function expand() {
      const on=frame.classList.toggle('fl-wide');
      label('full',on?'화면 축소':'화면 확대',full);
      get('full').focus({preventScroll:true});
    }
    get('full').onclick=expand;
    document.addEventListener('keydown', e=>{
      if (e.key==='Escape' && frame.classList.contains('fl-wide')) expand();
    },{signal:abort.signal});
    frame.onkeydown=e=>{
      if (e.target.closest('button,select,input')) return;
      if (e.key===' ') toggle();
      else if (e.key==='ArrowLeft') jump(audio.currentTime-5);
      else if (e.key==='ArrowRight') jump(audio.currentTime+5);
      else return;
      e.preventDefault();
    };
    const ro=new ResizeObserver(layout);
    ro.observe(frame);
    audio.ontimeupdate=()=>draw(audio.currentTime);
    audio.onplay=()=>{ align(); label('toggle','일시정지',pause); cancelAnimationFrame(raf); tick(); };
    audio.onpause=()=>{ cancelAnimationFrame(raf); label('toggle','재생',play); draw(audio.currentTime); };
    audio.onended=()=>{ draw(f.seconds); label('toggle','다시 재생',play); };
    audio.onerror=()=>{ get('msg').textContent='음성을 열 수 없어요. 위의 장면 이동 버튼으로 풀이를 볼 수 있어요.'; };
    audio.src=url;
    draw(0);
    align();
    current={key,root,audio,destroy() {
      ro.disconnect();
      abort.abort();
      cancelAnimationFrame(raf);
      audio.onpause=audio.ontimeupdate=audio.onerror=null;
      audio.pause();
      audio.removeAttribute('src');
      audio.load();
      URL.revokeObjectURL(url);
    }};
  }

  function view(sid,S,id,nav,shell,fetchLocked) {
    const films=S.films, film=films.find(f=>f.id===id);
    const key=state.th;
    if(current?.key===key && current.root.isConnected) return;
    stop();
    if(!film) {
      shell(nav+library(sid,films));
      return;
    }
    const next=films[films.indexOf(film)+1];
    shell(`<div class="th-nav"><a class="ib" href="${index(sid)}">← 풀이 영상</a>
      <h2>${film.id} · ${esc(film.title)}</h2></div>
      <div id="th-film"><div class="empty">영상을 준비하고 있어요…</div></div>
      <div class="th-go">${film.lessons.map(l=>`<a class="ib" href="#th/${sid}/l/${l}">${esc(S.lessonById[l].title)}</a>`).join('')}
      ${next?`<a class="ib primary" href="${link(sid,next)}">다음 영상 →</a>`:''}</div>`);
    const root=$('th-film');
    const path='films/'+id;
    Promise.all([fetchLocked(path+'.json'),fetchLocked(path+'.m4a','audio')]).then(([f,blob])=>{
      if (root.isConnected && state.tab==='th' && state.th===key && thOk()) mount(root,f,blob,sid==='company',key);
    }).catch(()=>{
      root.innerHTML='<div class="empty">영상을 불러오지 못했어요. <button type="button" class="ib">다시 열기</button></div>';
      root.querySelector('button').onclick=()=>view(sid,S,id,nav,shell,fetchLocked);
    });
  }
  return {view,stop};
})();
