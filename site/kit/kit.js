/* 개념서 초안 틀의 동작. <head>에서 defer 없이 불러온다(시안이 깜빡이지 않게).
   하는 일: 시안 전환 · 비교표 칸 이름 · 회상 카드 모두 펼치기 · 코드 줄 번호 · 그림 실패 처리 · 인쇄 */
(function () {
  'use strict';
  var KEY = 'theory-drafts:theme';
  var THEMES = [['line', '줄 노트'], ['grid', '모눈'], ['card', '카드']];
  var root = document.documentElement;
  var self = document.currentScript;

  function valid(t) { return THEMES.some(function (x) { return x[0] === t; }); }
  function stored() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }

  // 주소에 ?theme=grid 를 붙이면 저장된 선택을 건드리지 않고 그 시안으로 연다(확인용).
  var asked = new URLSearchParams(location.search).get('theme');
  var theme = valid(asked) ? asked : valid(stored()) ? stored() : 'grid';   // 고른 시안: 모눈
  root.dataset.theme = theme;

  // 밤 화면: 막대의 "밤" 단추로 고른 것이 먼저이고, 고른 적이 없으면 기기 설정을 따른다.
  // ?scheme=light | dark 로 이번만 바꿔 볼 수 있다(확인용).
  var SKEY = 'theory-drafts:scheme';
  var askedScheme = new URLSearchParams(location.search).get('scheme');
  var dark = window.matchMedia('(prefers-color-scheme: dark)');
  function okScheme(s) { return s === 'light' || s === 'dark'; }
  function storedScheme() { try { return localStorage.getItem(SKEY); } catch (e) { return null; } }
  function scheme() {
    var s = storedScheme();
    root.dataset.scheme = okScheme(root.dataset.schemeFixed) ? root.dataset.schemeFixed : okScheme(askedScheme) ? askedScheme : okScheme(s) ? s : dark.matches ? 'dark' : 'light';
    var b = document.querySelector('.kit-scheme button');
    if (b) b.setAttribute('aria-pressed', String(root.dataset.scheme === 'dark'));
  }
  scheme();
  if (dark.addEventListener) dark.addEventListener('change', scheme);
  function toggleScheme() {
    var next = root.dataset.scheme === 'dark' ? 'light' : 'dark';
    askedScheme = null;
    try { localStorage.setItem(SKEY, next); } catch (e) { /* 저장이 막히면 이번만 바뀐다 */ }
    root.dataset.scheme = next;
    scheme();
  }

  function setTheme(t) {
    if (!valid(t)) return;
    // 시안마다 높이가 달라서, 보고 있던 부품이 같은 자리에 오도록 맞춘다.
    var mark = null, top = 0, list = document.querySelectorAll('.sheet > *, .sec > *');
    for (var i = 0; i < list.length; i++) {
      var r = list[i].getBoundingClientRect();
      if (r.top > 60 && r.height) { mark = list[i]; top = r.top; break; }
    }
    root.dataset.theme = t;
    try { localStorage.setItem(KEY, t); } catch (e) { /* 저장이 막힌 브라우저에서는 이번만 바뀐다 */ }
    document.querySelectorAll('.kit-themes button').forEach(function (b) {
      b.setAttribute('aria-pressed', String(b.dataset.t === t));
    });
    if (mark && window.scrollY > 0) window.scrollBy(0, mark.getBoundingClientRect().top - top);
  }

  function bar() {
    if (root.dataset.kitBar === 'off') return;
    var nav = document.createElement('nav');
    nav.className = 'kit-bar';
    nav.setAttribute('aria-label', '초안 보기 설정');
    var home = document.createElement('a');
    home.href = self ? new URL('../index.html', self.src).href : 'index.html';
    home.textContent = '← 초안 목록';
    var group = document.createElement('div');
    group.className = 'kit-themes';
    group.setAttribute('role', 'group');
    group.setAttribute('aria-label', '디자인 시안');
    THEMES.forEach(function (x) {
      var b = document.createElement('button');
      b.type = 'button';
      b.dataset.t = x[0];
      b.textContent = x[1];
      b.setAttribute('aria-pressed', String(x[0] === root.dataset.theme));
      b.addEventListener('click', function () { setTheme(x[0]); });
      group.appendChild(b);
    });
    var night = document.createElement('div');
    night.className = 'kit-themes kit-scheme';
    var nb = document.createElement('button');
    nb.type = 'button';
    nb.textContent = '밤';
    nb.setAttribute('aria-label', '밤 화면');
    nb.setAttribute('aria-pressed', String(root.dataset.scheme === 'dark'));
    nb.addEventListener('click', toggleScheme);
    night.appendChild(nb);
    var right = document.createElement('div');
    right.className = 'kit-right';
    right.appendChild(night);
    right.appendChild(group);
    nav.appendChild(home);
    nav.appendChild(right);
    document.body.insertBefore(nav, document.body.firstChild);
  }

  // 손그림(.sk)의 선을 살짝 삐뚤게 하는 필터. 카드 시안에서는 쓰지 않는다.
  function wobble() {
    var box = document.createElement('div');
    // 화살촉(class="arr")도 여기에 한 번만 둔다. 색은 kit.css의 .kit-defs가 정한다.
    var head = function (id) {
      return '<marker id="' + id + '" viewBox="0 0 12 12" refX="10" refY="6" markerWidth="10" markerHeight="10" markerUnits="userSpaceOnUse" orient="auto"><path d="M3 2L10 6L3 10"/></marker>';
    };
    box.innerHTML = '<svg class="kit-defs" width="0" height="0" aria-hidden="true" style="position:absolute"><filter id="kit-wob" x="-8%" y="-8%" width="116%" height="116%">' +
      '<feTurbulence type="fractalNoise" baseFrequency="0.04" numOctaves="2" seed="7" result="n"/>' +
      '<feDisplacementMap in="SourceGraphic" in2="n" scale="2.6" xChannelSelector="R" yChannelSelector="G"/></filter>' +
      head('kit-arr') + head('kit-arr-w') + head('kit-arr-ok') + '</svg>';
    document.body.appendChild(box.firstChild);
    root.classList.add('kit-wob');
  }

  // 넓은 손그림(svg.sk.wide): 도형은 g.sk-g로 묶어 삐뚤게 하고, 글자는 그 밖(맨 위)에 반듯하게 둔다.
  // transform이 걸린 묶음 안의 글자는 자리가 틀어지므로 옮기지 않는다.
  function draws() {
    var NS = 'http://www.w3.org/2000/svg';
    document.querySelectorAll('svg.sk.wide').forEach(function (svg) {
      if (svg.querySelector(':scope > g.sk-g')) return;
      var g = document.createElementNS(NS, 'g');
      g.setAttribute('class', 'sk-g');
      var vb = svg.viewBox.baseVal;
      if (vb && vb.width) {   // 가로줄 하나뿐인 그림도 필터 영역이 0이 되지 않게 한다
        var pad = document.createElementNS(NS, 'rect');
        pad.setAttribute('class', 'pad');
        pad.setAttribute('x', vb.x); pad.setAttribute('y', vb.y);
        pad.setAttribute('width', vb.width); pad.setAttribute('height', vb.height);
        g.appendChild(pad);
      }
      while (svg.firstChild) g.appendChild(svg.firstChild);
      var texts = [].filter.call(g.querySelectorAll('text'), function (t) {
        for (var p = t.parentNode; p !== g; p = p.parentNode) if (p.hasAttribute('transform')) return false;
        return true;
      });
      svg.appendChild(g);
      texts.forEach(function (t) { svg.appendChild(t); });
    });
  }

  // 비교표: 머리글을 칸마다 data-label로 옮긴다(휴대폰에서 카드로 접힐 때 칸 이름이 된다).
  function tables() {
    document.querySelectorAll('table.cmp').forEach(function (t) {
      var heads = [].map.call(t.querySelectorAll('thead th'), function (th) { return th.textContent.trim(); });
      t.querySelectorAll('tbody tr').forEach(function (tr) {
        [].forEach.call(tr.children, function (cell, i) {
          if (cell.tagName === 'TD' && !cell.dataset.label) cell.dataset.label = heads[i] || '';
        });
      });
    });
  }

  // 회상 카드 묶음(.recalls)에 "모두 펼치기 / 모두 가리기" 단추를 단다.
  function recalls() {
    document.querySelectorAll('.recalls').forEach(function (g) {
      var cards = g.querySelectorAll('details.recall');
      if (cards.length < 2) return;
      var ctl = document.createElement('div');
      ctl.className = 'recalls-ctl';
      var b = document.createElement('button');
      b.type = 'button';
      function label() {
        var allOpen = [].every.call(cards, function (d) { return d.open; });
        b.textContent = allOpen ? '모두 가리기' : '모두 펼치기';
        return allOpen;
      }
      b.addEventListener('click', function () {
        var open = !label();
        cards.forEach(function (d) { d.open = open; });
        label();
      });
      cards.forEach(function (d) { d.addEventListener('toggle', label); });
      label();
      ctl.appendChild(b);
      g.insertBefore(ctl, g.firstChild);
    });
  }

  // 코드: <pre class="code" data-ln data-hl="3,5">는 줄마다 번호를 붙이고 3·5번 줄을 칠한다.
  function codes() {
    document.querySelectorAll('pre.code[data-ln], pre.code[data-hl]').forEach(function (pre) {
      var hl = (pre.dataset.hl || '').split(',').map(Number);
      var code = pre.querySelector('code') || pre;
      var lines = code.innerHTML.replace(/^\n/, '').replace(/\n\s*$/, '').split('\n');
      code.innerHTML = lines.map(function (s, i) {
        return '<span class="l' + (hl.indexOf(i + 1) >= 0 ? ' hl' : '') + '">' + (s || ' ') + '</span>';
      }).join('');
    });
  }

  // 그림이 불러와지지 않으면 "원본 보기" 링크로 바꾼다. data-href가 있으면 그 주소로 보낸다.
  function figFail(img) {
    if (!img || !img.parentNode || !img.closest('.fig')) return;
    var a = document.createElement('a');
    a.className = 'fig-link';
    a.href = img.dataset.href || img.currentSrc || img.src;
    a.target = '_blank';
    a.rel = 'noopener noreferrer';
    a.textContent = '원본 보기';
    if (img.alt) a.title = img.alt;
    img.parentNode.replaceChild(a, img);
  }
  document.addEventListener('error', function (e) {
    if (e.target && e.target.tagName === 'IMG') figFail(e.target);
  }, true);

  // 인쇄할 때는 회상 카드의 답을 모두 펼친다.
  var wasOpen = [];
  window.addEventListener('beforeprint', function () {
    wasOpen = [].map.call(document.querySelectorAll('details.recall'), function (d) { var o = d.open; d.open = true; return o; });
  });
  window.addEventListener('afterprint', function () {
    document.querySelectorAll('details.recall').forEach(function (d, i) { d.open = !!wasOpen[i]; });
  });

  function ready() {
    bar(); wobble(); draws(); tables(); recalls(); codes();
    document.querySelectorAll('.fig img').forEach(function (img) {
      if (img.complete && img.naturalWidth === 0 && img.getAttribute('src')) figFail(img);
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ready);
  else ready();

  window.kit = { setTheme: setTheme, figFail: figFail };
})();
