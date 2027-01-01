// 음성의 실제 재생 시각이 장면·필기·자막의 공통 기준이다.
const TheoryFilms = (() => {
  const clock = t => {
    // 오디오 샘플 단위로 나눈 299.999초도 5:00으로 표시한다.
    const seconds = Math.floor(t+.002);
    return Math.floor(seconds/60)+':'+String(seconds%60).padStart(2,'0');
  };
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
  function library(sid, S, filter) {
    const groups = [...new Set(S.films.map(f=>f.series || '실전 풀이'))];
    const lesson = filter?.startsWith('l-') && S.lessonById[filter.slice(2)];
    const selected = groups.findIndex((_, i) => filter==='set-'+i);
    const pills = [['전체', '', S.films.length], ...groups.map((name,i)=>
      [name,'set-'+i,S.films.filter(f=>(f.series || '실전 풀이')===name).length])];
    const nav = lesson
      ? `<div class="th-go"><a class="ib" href="#th/${sid}/l/${esc(lesson.id)}">← 개념서</a>
          <b>${esc(lesson.title)}</b><a class="ib" href="${index(sid)}">전체 영상</a></div>`
      : `<nav aria-label="영상 묶음" class="fl-groups">${pills.map(([title,k,count],i)=>
          `<a class="ib" href="${index(sid)+(k?'/'+k:'')}" aria-current="${selected===i-1}">${esc(title)} <small>${count}</small></a>`).join('')}</nav>`;
    const suffix = lesson || selected>=0 ? '/'+esc(filter) : '';
    return nav + groups.map((name,i)=>{
      if (selected>=0 && selected!==i) return '';
      const list=S.films.filter(f=>(f.series || '실전 풀이')===name && (!lesson || f.lessons.includes(lesson.id)));
      if (!list.length) return '';
      const minutes=Math.round(list.reduce((sum,f)=>sum+f.seconds,0)/60);
      return `<section class="fl-list"><h3>${esc(name)} <small>${list.length}편 · 약 ${minutes}분</small></h3>
        ${list.map(f => `<a href="${link(sid,f)+suffix}">
          <i>${f.id}</i><span><small>${esc(f.tag || group(f.id))}</small><b>${esc(f.title)}</b></span>
          <time>${clock(f.seconds)}</time>${play}</a>`).join('')}</section>`;
    }).join('');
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
  function treeDiagram({labels,active,visited}) {
    // 완전 이진 트리의 배열 첨자는 1부터 시작한다.
    function point(n) {
      const level = Math.floor(Math.log2(n)), count=2**level;
      return [320*(n-count+.5)/count, 21+level*45];
    }
    const lines = labels.map((_,i)=>{
      if(!i) return '';
      const [x,y]=point(i+1), [px,py]=point((i+1)>>1);
      return `<path d="M${px} ${py} L${x} ${y}" stroke="${active===i+1?'#217967':'#b0c2cd'}" stroke-width="${active===i+1?3:2}"/>`;
    }).join('');
    const nodes = labels.map((label,i)=>{
      const [x,y]=point(i+1);
      const fill = active===i+1?'#ffe0a4':visited.includes(i+1)?'#c7efdf':'#f2f6fa';
      return `<g transform="translate(${x},${y})"><circle r="17" fill="${fill}" stroke="#8aabba"/>
        <text y="5" text-anchor="middle">${esc(label)}</text><text class="fl-tiny" x="21" y="5">${i+1}</text></g>`;
    }).join('');
    return `<svg class="fl-fig" viewBox="0 0 320 132" role="img" aria-label="이진 트리, 현재 노드 ${esc(labels[active-1]||'없음')}">${lines}${nodes}</svg>`;
  }
  function ringDiagram({labels,front,rear}) {
    const nodes=labels.map((val,i)=>{
      const x=i===0||i===3?83:217, y=i<2?28:96;
      const mark=[i===front?'F':'',i===rear?'R':''].filter(Boolean).join(',');
      return `<g transform="translate(${x},${y})"><rect x="-28" y="-19" width="56" height="38" rx="7"
        fill="${i===front?'#ffdfd7':i===rear?'#c7efdf':'#f2f6fa'}" stroke="#91adba"/>
        <text text-anchor="middle" y="5">${esc(val)}</text>
        <text text-anchor="middle" x="${x<150?-43:43}" y="5" class="fl-tiny">[${i}]</text>
        <text text-anchor="middle" x="${x<150?-67:67}" y="5">${mark}</text></g>`;
    }).join('');
    return `<svg class="fl-fig" viewBox="0 0 300 124" role="img" aria-label="원형 큐, 앞 ${front}, 뒤 ${rear}">
      <path d="M116 28H183m-6-5 6 5-6 5M217 51V73m-5-6 5 6 5-6M184 96H117m6-5-6 5 6 5M83 73V51m-5 6 5-6 5 6"
        fill="none" stroke="#527c8a" stroke-width="2" stroke-linejoin="round"/>${nodes}</svg>`;
  }
  function drawing(s) {
    if (s.stack) return `<div class="fl-stack"><small>${esc(s.stack.label)} </small>
      ${s.stack.items.length?s.stack.items.map(x=>`<b>${esc(x)}</b>`).join(' '):'∅'}
      ${s.stack.items.length?'<small> ← 맨 위</small>':''}</div>`;
    if (s.tree) return treeDiagram(s.tree);
    if (s.ring) return ringDiagram(s.ring);
    if (s.bits) return `<div class="fl-bits">${[...s.bits].map((v,j)=>
      `<span><small>${2**(7-j)}</small><b class="${v==='1'?'lit':''}">${esc(v)}</b></span>`).join('')}</div>`;
    if (s.order) return `<div class="fl-sort">${s.order.values.map((v,i)=>
      `<span><b class="${i<s.order.locked?'lit':''}" style="height:${v*16}%">${esc(v)}</b>
        <small class="${i===s.order.watch?'watch':''}">[${i}]</small></span>`).join('')}</div>`;
    if (s.frames) return `<div class="fl-stack"><small>호출 순서</small> ${s.frames.map((v,i)=>
      (i?' → ':'')+`<b>${esc(v)}</b>`).join('')}</div>`;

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
      const rows = [...src.querySelectorAll('.on')];
      if (rows.length && src.scrollHeight>src.clientHeight) {
        const top = rows[0].offsetTop, last = rows.at(-1);
        const bottom = last.offsetTop + last.offsetHeight;
        const row = rows.find(r=>r.querySelector('.fl-hole')) || rows[0];
        src.scrollTop = bottom-top <= src.clientHeight
          ? (top+bottom-src.clientHeight)/2
          : row.offsetTop - (src.clientHeight-row.offsetHeight)/2;
      }
    }
    // 앞 장면에서 확정한 식만 모은다. 되감으면 뒤에서 채운 식도 다시 빈칸이 된다.
    const blanks = new Map();
    if (f.steps.some(s=>s.fills)) {
      const fragment = document.createDocumentFragment();
      src.querySelectorAll('span').forEach(el=>{
        const parts = el.textContent.split(/([①-⑳])/u);
        if (parts.length<2) return;
        parts.forEach((v,j)=>{
          if (!(j%2)) fragment.append(v);
          else {
            const slot=document.createElement('mark');
            slot.className='fl-hole';
            slot.textContent=v;
            if(!blanks.has(v)) blanks.set(v,[]);
            blanks.get(v).push(slot);
            fragment.append(slot);
          }
        });
        el.replaceChildren(fragment);
      });
    }
    let filledTo=-2;
    function fillTo(last) {
      if(!blanks.size || filledTo===last) return;
      filledTo=last;
      const filled=Object.assign({},...f.steps.slice(0,last+1).map(x=>x.fills));
      for(const [symbol,slots] of blanks) {
        for(const slot of slots) {
          slot.textContent=filled[symbol] || symbol;
          slot.classList.toggle('done',!!filled[symbol]);
          slot.title=filled[symbol]?symbol+' '+filled[symbol]:symbol;
        }
      }
      layout();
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
      fillTo(p>=.4 ? i : i-1);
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

  function view(sid,S,id,nav,shell,fetchLocked,origin) {
    const films=S.films, film=films.find(f=>f.id===id);
    const key=state.th;
    if(current?.key===key && current.root.isConnected) return;
    stop();
    if(!film) {
      shell(nav+library(sid,S,id));
      return;
    }
    const series = [...new Set(films.map(f=>f.series))];
    const seen = origin?.startsWith('l-') ? films.filter(f=>f.lessons.includes(origin.slice(2))) :
      origin?.startsWith('set-') ? films.filter(f=>f.series===series[+origin.slice(4)]) : films;
    const list = seen.includes(film) ? seen : films;
    const suffix = list!==films && /^(set-\d+|l-[\w-]+)$/.test(origin) ? '/'+origin : '';
    const next=list[list.indexOf(film)+1];
    shell(`<div class="th-nav"><a class="ib" href="${index(sid)+suffix}">← 풀이 영상</a>
      <h2>${film.id} · ${esc(film.title)}</h2></div>
      <div id="th-film"><div class="empty">영상을 준비하고 있어요…</div></div>
      <div class="th-go">${film.lessons.map(l=>`<a class="ib" href="#th/${sid}/l/${l}">${esc(S.lessonById[l].title)}</a>`).join('')}
      ${next?`<a class="ib primary" href="${link(sid,next)+suffix}">다음 영상 →</a>`:''}</div>`);
    const root=$('th-film');
    const path='films/'+id;
    Promise.all([fetchLocked(path+'.json'),fetchLocked(path+'.m4a','audio')]).then(([f,blob])=>{
      if (root.isConnected && state.tab==='th' && state.th===key && thOk()) mount(root,f,blob,sid==='company',key);
    }).catch(()=>{
      root.innerHTML='<div class="empty">영상을 불러오지 못했어요. <button type="button" class="ib">다시 열기</button></div>';
      root.querySelector('button').onclick=()=>view(sid,S,id,nav,shell,fetchLocked,origin);
    });
  }
  return {view,stop};
})();
