/* 정보처리기사 개념서 읽기 화면 (서버 없이 JSON만으로 그린다).
 * TheoryBooks.mount(el, {book, lessonId, assetBase, onLesson(lessonId), questionHref(questionId)})
 * 구성: 단원 탭 → 단원 안의 주제 탭 → 암기법(항상 보임) → 핵심 개념 → 대표 예시·그림 → 회상 질문 → 확인 문제
 */
(function () {
  'use strict';
  var WIDE = /\.png$|(?:diary-chat-architecture|detail-encryption|detail-transaction)\.svg$/i;   // 가로로 넓게 보여 줄 그림

  var ESC = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
  function esc(v) { return v == null ? '' : String(v).replace(/[&<>"']/g, function (c) { return ESC[c]; }); }
  var uid = 0;

  // 문제 지문: ``` 코드 블록만 따로 그리고 나머지는 줄바꿈을 살린 글로 둔다.
  function richText(text) {
    var parts = String(text || '').split(/```[a-zA-Z0-9+#-]*\n?/);
    return parts.map(function (p, i) {
      if (i % 2) return '<pre class="tbk-code"><code>' + esc(p.replace(/\n$/, '')) + '</code></pre>';
      p = p.replace(/^\n+|\n+$/g, '');
      return p ? '<p class="tbk-pre">' + esc(p) + '</p>' : '';
    }).join('');
  }

  function Reader(el, opts) {
    this.el = el;
    this.book = opts.book;
    this.assetBase = opts.assetBase || '';
    this.onLesson = opts.onLesson;
    this.questionHref = opts.questionHref;
    this.id = 'tbk' + (++uid);
    var lessons = this.book.lessons || [];
    this.lesson = lessons.filter(function (l) { return l.id === opts.lessonId; })[0] || lessons[0];
    this.onClick = this.handleClick.bind(this);
    this.onKey = this.handleKey.bind(this);
    el.addEventListener('click', this.onClick);
    el.addEventListener('keydown', this.onKey);
    this.render();
  }

  Reader.prototype.asset = function (src) {
    if (!src) return '';
    return /^(?:[a-z]+:|\/|\.\.?\/)/i.test(src) ? src : this.assetBase + src;
  };

  Reader.prototype.unitTitle = function (unit) {
    var br = ((this.book.overview || {}).branches || []).filter(function (b) { return b.unit === unit; })[0];
    return br ? br.title : '';
  };

  Reader.prototype.setLesson = function (id, opt) {
    var l = this.book.lessons.filter(function (x) { return x.id === id; })[0];
    if (!l) return;
    this.lesson = l;
    this.render();
    opt = opt || {};
    if (opt.focusTab) {
      var t = this.el.querySelector('[data-tbk-topic="' + id + '"]');
      if (t) t.focus({ preventScroll: true });
    } else if (opt.scroll) {
      var top = this.el.getBoundingClientRect().top + window.pageYOffset - 12;
      if (this.el.getBoundingClientRect().top < 0) window.scrollTo({ top: top, behavior: 'smooth' });
    }
    if (opt.notify && typeof this.onLesson === 'function') this.onLesson(id);
  };

  Reader.prototype.handleClick = function (e) {
    var t = e.target.closest('[data-tbk-topic],[data-tbk-unit],[data-tbk-go]');
    if (!t || !this.el.contains(t)) return;
    var lessons = this.book.lessons, id;
    if (t.dataset.tbkTopic) id = t.dataset.tbkTopic;
    else if (t.dataset.tbkUnit) {
      var u = t.dataset.tbkUnit;
      id = (lessons.filter(function (l) { return l.unit === u; })[0] || {}).id;
    } else id = t.dataset.tbkGo;
    if (!id || id === this.lesson.id) return;
    this.setLesson(id, { notify: true, scroll: !t.dataset.tbkTopic });
  };

  Reader.prototype.handleKey = function (e) {
    var t = e.target.closest('[data-tbk-topic]');
    if (!t) return;
    var tabs = Array.prototype.slice.call(this.el.querySelectorAll('[data-tbk-topic]'));
    var i = tabs.indexOf(t), n;
    if (e.key === 'ArrowRight') n = (i + 1) % tabs.length;
    if (e.key === 'ArrowLeft') n = (i - 1 + tabs.length) % tabs.length;
    if (e.key === 'Home') n = 0;
    if (e.key === 'End') n = tabs.length - 1;
    if (n === undefined) return;
    e.preventDefault();
    this.setLesson(tabs[n].dataset.tbkTopic, { notify: true, focusTab: true });
  };

  Reader.prototype.destroy = function () {
    this.el.removeEventListener('click', this.onClick);
    this.el.removeEventListener('keydown', this.onKey);
    this.el.innerHTML = '';
  };

  /* ---------- 조각 ---------- */

  function formula(f) {
    return '<div class="tbk-formula"><span class="tbk-formula-label">공식</span><div class="tbk-formula-expr">' + esc(f.expression) + '</div>' +
      (f.symbols ? '<p class="tbk-formula-sym">' + esc(f.symbols) + '</p>' : '') +
      (f.note ? '<p class="tbk-formula-note">' + esc(f.note) + '</p>' : '') + '</div>';
  }
  function association(text) {
    return text ? '<p class="tbk-assoc"><b>연상 연결</b>' + esc(text) + '</p>' : '';
  }

  function memoryAid(m) {
    if (m.formula) return '<div class="tbk-aid tbk-aid-formula"><h4>' + esc(m.scope || m.cue) + '</h4>' + formula(m.formula) + '</div>';
    var h = '<div class="tbk-aid"><div class="tbk-aid-cue">' + (m.scope ? '<span>' + esc(m.scope) + '</span>' : '') +
      '<strong class="tbk-hl">' + esc(m.cue) + '</strong></div><div class="tbk-aid-body"><p class="tbk-aid-meaning">' + esc(m.meaning) + '</p>' + association(m.association);
    if (m.word_hook) h += '<div class="tbk-hook-word"><b>익숙한 말로 떠올리기 · 보조 연상</b><strong>' + esc(m.word_hook.phrase) + '</strong><p>' + esc(m.word_hook.mapping) + '</p>' + (m.word_hook.note ? '<small>' + esc(m.word_hook.note) + '</small>' : '') + '</div>';
    if (m.goal) h += '<p class="tbk-aid-goal"><b>외우는 목적</b> ' + esc(m.goal) + '</p>';
    if (m.kind) h += '<small class="tbk-aid-kind">' + esc(m.kind) + '</small>';
    if (m.note) h += '<small>' + esc(m.note) + '</small>';
    if (m.parts && m.parts.length) h += '<div class="tbk-aid-parts">' + m.parts.map(function (p) {
      return '<div><b>' + esc(p.cue) + ' = ' + esc(p.meaning) + '</b>' + (p.why ? '<span>' + esc(p.why) + '</span>' : '') + '</div>';
    }).join('') + '</div>';
    if (m.abbreviations && m.abbreviations.length) h += '<details class="tbk-aid-abbr"><summary>영문 이름 풀어 보기</summary>' + m.abbreviations.map(function (a) {
      return '<p><b>' + esc(a.short) + '</b> (' + esc(a.full) + ')<br>' + esc(a.meaning) + '</p>';
    }).join('') + '</details>';
    return h + '</div></div>';
  }

  function conceptMemory(c) {
    if (c.formula) return formula(c.formula);
    return (c.mnemonic ? '<p class="tbk-mn"><span>암기</span><strong class="tbk-hl">' + esc(c.mnemonic) + '</strong></p>' : '') + association(c.association);
  }

  function concept(c) {
    var h = '<section class="tbk-concept' + (c.facets && c.facets.length ? ' tbk-concept-wide' : '') + '">' +
      '<div class="tbk-concept-head"><h4>' + esc(c.name) + (c.english ? '<small>' + esc(c.english.full) + '</small>' : '') + '</h4>' +
      (c.key ? '<span class="tbk-key">' + esc(c.key) + '</span>' : '') + '</div>';
    if (c.goal) h += '<p class="tbk-concept-goal"><b>목표</b>' + esc(c.goal) + '</p>';
    if (c.english && c.english.meaning) h += '<p class="tbk-english">' + esc(c.english.meaning) + '</p>';
    h += '<p class="tbk-def">' + esc(c.definition) + '</p>';
    if (c.facets && c.facets.length) h += '<div class="tbk-facets">' + c.facets.map(function (f) {
      return '<section><h5>' + esc(f.cue) + ' · ' + esc(f.name) + (f.english ? ' <small>(' + esc(f.english) + ')</small>' : '') + '</h5><p>' + esc(f.meaning) + '</p>' + (f.why ? '<p><b>왜?</b> ' + esc(f.why) + '</p>' : '') + '</section>';
    }).join('') + '</div>';
    h += conceptMemory(c);
    if (c.difference) h += '<details class="tbk-more"><summary>조금 더 구별하기</summary><p>' + esc(c.difference) + '</p></details>';
    return h + '</section>';
  }

  Reader.prototype.visuals = function (l) {
    var self = this, b = this.book;
    if (!l.visuals || !l.visuals.length) return '';
    return '<h3>그림·표로 더 선명하게</h3><div class="tbk-visuals">' + l.visuals.map(function (v) {
      var body;
      if (v.kind === 'table') {
        body = '<div class="tbk-table" role="region" tabindex="0" aria-label="' + esc(v.title) + '"><table><thead><tr>' +
          (v.columns || []).map(function (c) { return '<th scope="col">' + esc(c) + '</th>'; }).join('') + '</tr></thead><tbody>' +
          (v.rows || []).map(function (row) {
            return '<tr>' + row.map(function (cell, i) { return i === 0 ? '<th scope="row">' + esc(cell) + '</th>' : '<td>' + esc(cell) + '</td>'; }).join('') + '</tr>';
          }).join('') + '</tbody></table></div>';
      } else {
        var src = self.asset(v.src);
        body = '<a class="tbk-img' + (WIDE.test(v.src) ? ' tbk-img-wide' : '') + '" href="' + esc(src) + '" target="_blank" rel="noopener" aria-label="' + esc(v.title) + ' 크게 보기"><img src="' + esc(src) + '" alt="' + esc(v.alt) + '" loading="lazy"></a>';
      }
      var links = (v.source_ids || []).map(function (id) { return (b.sources || []).filter(function (s) { return s.id === id; })[0]; })
        .filter(function (s) { return s && s.url; })
        .map(function (s) { return '<a class="tbk-src-link" href="' + esc(s.url) + '" target="_blank" rel="noopener">' + esc(s.label) + ' ↗</a>'; }).join(' ');
      return '<figure class="tbk-visual"><h4>' + esc(v.title) + '</h4>' + body +
        (v.takeaway ? '<p class="tbk-takeaway"><span>볼 포인트</span>' + esc(v.takeaway) + '</p>' : '') +
        '<figcaption>' + esc(v.caption) + '</figcaption>' + links + '</figure>';
    }).join('') + '</div>';
  };

  Reader.prototype.questions = function (l) {
    var self = this, qs = l.questions || [];
    if (!qs.length) return '';
    return '<section class="tbk-quiz" aria-label="확인 문제"><h3>이해했는지 짧게 확인해요</h3><p class="tbk-quiz-sub">' + qs.length + '문항 · 먼저 머릿속으로 답한 뒤 확인하세요.</p><ol>' + qs.map(function (q) {
      var href = null;
      if (typeof self.questionHref === 'function') {
        try { href = self.questionHref(q.bank_id || q.question_id || q.id); } catch (err) { href = null; }
      }
      var meta = [q.type, q.difficulty].filter(Boolean).map(esc).join(' · ');
      var h = '<li class="tbk-q">' + (meta ? '<span class="tbk-q-meta">' + meta + '</span>' : '') + '<div class="tbk-q-prompt">' + richText(q.prompt) + '</div>';
      if (href) {
        h += '<a class="tbk-q-go" href="' + esc(href) + '">문제 풀러 가기 →</a>';
      } else {
        if (q.hints && q.hints.length) h += '<details class="tbk-more"><summary>힌트</summary><ol class="tbk-hints">' + q.hints.map(function (x) { return '<li>' + esc(x) + '</li>'; }).join('') + '</ol></details>';
        h += '<details class="tbk-answer"><summary>정답·해설 보기</summary><div class="tbk-answer-body"><b>정답</b>' + richText(q.answer) +
          (q.explanation ? '<b>해설</b><p>' + esc(q.explanation) + '</p>' : '') +
          (q.rubric && q.rubric.length ? '<b>채점 기준</b><ul>' + q.rubric.map(function (r) { return '<li>' + esc(r) + '</li>'; }).join('') + '</ul>' : '') +
          (q.mnemonic ? '<p class="tbk-mn"><span>암기</span><strong class="tbk-hl">' + esc(q.mnemonic) + '</strong></p>' : '') + '</div></details>';
      }
      return h + '</li>';
    }).join('') + '</ol></section>';
  };

  Reader.prototype.examFocus = function (l) {
    var f = l.exam_focus;
    if (!f) return '';
    return '<section class="tbk-focus"><span class="tbk-eyebrow">' + esc(f.priority) + ' · 학습 기준</span><h3>여기까지 알면, 문제로 넘어가요</h3>' +
      (f.must_know ? '<p><b>잡을 핵심</b> ' + esc(f.must_know) + '</p>' : '') +
      ((f.steps && f.steps.length) || f.trap ? '<details class="tbk-more"><summary>풀이 순서 · 자주 헷갈리는 지점</summary>' +
        (f.steps && f.steps.length ? '<ol>' + f.steps.map(function (s) { return '<li>' + esc(s) + '</li>'; }).join('') + '</ol>' : '') +
        (f.trap ? '<p><b>주의할 차이</b> ' + esc(f.trap) + '</p>' : '') + '</details>' : '') +
      (f.stop_line ? '<p class="tbk-stop"><b>공부 범위</b> ' + esc(f.stop_line) + '</p>' : '') + '</section>';
  };

  Reader.prototype.sources = function (l) {
    var b = this.book;
    var list = (l.source_ids || []).map(function (id) { return (b.sources || []).filter(function (s) { return s.id === id; })[0]; }).filter(Boolean);
    return '<details class="tbk-sources"><summary>이 주제의 근거 · 자료 성격</summary><p>프로젝트 기록은 해당 문서에서 확인한 범위입니다. 패턴 설계·숫자 조건 등 가정은 학습을 위한 대입이며 실제 구현 실적으로 해석하지 않습니다.</p>' +
      (list.length ? '<ul>' + list.map(function (s) {
        return '<li><b>' + esc(s.label) + '</b><p>' + esc([s.kind, s.summary].filter(Boolean).join(' · ')) + '</p>' +
          (s.url ? '<a href="' + esc(s.url) + '" target="_blank" rel="noopener">출처 열기 ↗</a>' : '') + '</li>';
      }).join('') + '</ul>' : '') +
      (b.practice_note ? '<p>' + esc(b.practice_note) + '</p>' : '') + (b.scope_note ? '<p>' + esc(b.scope_note) + '</p>' : '') + '</details>';
  };

  Reader.prototype.render = function () {
    var self = this, b = this.book, l = this.lesson, id = this.id;
    if (!l) { this.el.innerHTML = '<div class="tbk"><p class="tbk-empty">주제가 없습니다.</p></div>'; return; }
    var lessons = b.lessons, index = lessons.indexOf(l);
    var units = (b.units && b.units.length ? b.units : lessons.map(function (x) { return x.unit; }))
      .filter(function (u, i, a) { return a.indexOf(u) === i; });
    var unitLessons = lessons.filter(function (x) { return x.unit === l.unit; });
    var topicIndex = unitLessons.indexOf(l);
    var d = l.diagram || {};
    var dsrc = this.asset(d.src);
    var prev = lessons[index - 1], next = lessons[index + 1];

    var h = '<div class="tbk">';
    if (units.length > 1) {
      h += '<div class="tbk-units" role="group" aria-label="개념서 단원">' + units.map(function (u) {
        var t = self.unitTitle(u);
        return '<button type="button" data-tbk-unit="' + esc(u) + '" aria-pressed="' + (u === l.unit) + '"><span>' + esc(u) + '</span>' + (t ? '<small>' + esc(t) + '</small>' : '') + '</button>';
      }).join('') + '</div>';
    }
    h += '<div class="tbk-topic-head"><span>' + esc(l.unit) + ' 안의 주제</span><span>' + (topicIndex + 1) + ' / ' + unitLessons.length + '</span></div>';
    h += '<div class="tbk-topics" role="tablist" aria-label="' + esc(l.unit) + ' 주제">' + unitLessons.map(function (x) {
      var on = x.id === l.id;
      return '<button type="button" role="tab" id="' + id + '-tab-' + esc(x.id) + '" data-tbk-topic="' + esc(x.id) + '" aria-selected="' + on + '" aria-controls="' + id + '-panel" tabindex="' + (on ? 0 : -1) + '">' + esc(x.tab_title || x.title) + '</button>';
    }).join('') + '</div>';

    h += '<article class="tbk-chapter" id="' + id + '-panel" role="tabpanel" aria-labelledby="' + id + '-tab-' + esc(l.id) + '">';
    h += '<span class="tbk-eyebrow">' + esc(l.unit) + ' · ' + esc(l.category || l.tab_title) + ' · ' + (l.concepts || []).length + '개 개념</span>';
    h += '<h2>' + esc(l.title) + '</h2>';
    if (l.hook) h += '<p class="tbk-lead">' + esc(l.hook) + '</p>';
    if (l.goal) h += '<p class="tbk-goal"><b>이 주제의 목표</b>' + esc(l.goal) + '</p>';
    if (l.memory_aids && l.memory_aids.length) h += '<section class="tbk-memories" aria-label="암기법"><h3>먼저 잡아둘 암기법</h3>' + l.memory_aids.map(memoryAid).join('') + '</section>';
    h += this.examFocus(l);
    h += '<h3>핵심 개념</h3><div class="tbk-concepts">' + (l.concepts || []).map(concept).join('') + '</div>';
    if (l.example || dsrc) {
      h += '<h3>예시 하나로 연결하기</h3><div class="tbk-scene' + (WIDE.test(d.src || '') ? ' tbk-scene-wide' : '') + '"><div>' +
        (l.example_label ? '<span class="tbk-evidence">' + esc(l.example_label) + '</span>' : '') + '<p>' + esc(l.example) + '</p></div>' +
        (dsrc ? '<figure><a href="' + esc(dsrc) + '" target="_blank" rel="noopener" aria-label="그림 크게 보기"><img src="' + esc(dsrc) + '" alt="' + esc(d.alt) + '" loading="lazy"></a><figcaption>' + esc(d.alt) + ' <a href="' + esc(dsrc) + '" target="_blank" rel="noopener">크게 보기 ↗</a></figcaption></figure>' : '') + '</div>';
    }
    h += this.visuals(l);
    if (l.compare && l.compare.length) h += '<h3>여기서 헷갈리지 않기</h3><div class="tbk-compare">' + l.compare.map(function (c) {
      return '<div><b>' + esc(c[0]) + ' <span aria-label="비교">↔</span> ' + esc(c[1]) + '</b><p>' + esc(c[2]) + '</p></div>';
    }).join('') + '</div>';
    if (l.recall) h += '<div class="tbk-recall"><span>화면에서 눈을 떼고 말해보기</span><p>' + esc(l.recall) + '</p></div>';
    h += this.questions(l);
    h += this.sources(l);
    h += '</article>';
    h += '<nav class="tbk-bottom" aria-label="주제 이동">' +
      '<button type="button" ' + (prev ? 'data-tbk-go="' + esc(prev.id) + '"' : 'disabled') + '>← ' + (prev ? esc(prev.tab_title || prev.title) : '이전 주제') + '</button>' +
      '<button type="button" ' + (next ? 'data-tbk-go="' + esc(next.id) + '"' : 'disabled') + '>' + (next ? esc(next.tab_title || next.title) : '다음 주제') + ' →</button></nav>';
    h += '</div>';
    this.el.innerHTML = h;
  };

  window.TheoryBooks = {
    mount: function (el, opts) {
      if (!el || !opts || !opts.book) throw new Error('TheoryBooks.mount: el과 book이 필요합니다.');
      if (el.__tbk) el.__tbk.destroy();
      var r = new Reader(el, opts);
      el.__tbk = r;
      return {
        setLesson: function (id) { r.setLesson(id); },
        get lessonId() { return r.lesson && r.lesson.id; },
        destroy: function () { r.destroy(); el.__tbk = null; }
      };
    },
    escape: esc
  };
})();
