/* SignalSwarm qualified contact form (fpietrosanti/signalswarm.net#4) */
(function () {
  var form = document.getElementById('lead'); if (!form) return;
  var T = window.LF_T || {}, t0 = Date.now(), cur = 0;
  var steps = form.querySelectorAll('.step'), prog = form.querySelectorAll('.lf-prog li');
  var back = form.querySelector('.lf-back'), next = form.querySelector('.lf-next'), send = form.querySelector('.lf-send');
  var err = form.querySelector('.lf-err'), count = form.querySelector('.lf-count');
  var ok = form.parentNode.querySelector('.lead-ok'), fail = form.parentNode.querySelector('.lf-fail');
  var MULTI = ['services', 'assets', 'delivery', 'infrastructure', 'security'];

  function show(n) {
    cur = n;
    steps.forEach(function (s, i) { s.hidden = i !== n; });
    prog.forEach(function (li, i) { li.classList.toggle('on', i === n); li.classList.toggle('done', i < n); });
    back.hidden = n === 0; next.hidden = n === steps.length - 1; send.hidden = n !== steps.length - 1;
    count.textContent = (T.step_of || '').replace('{n}', n + 1).replace('{t}', steps.length);
    err.hidden = true;
  }
  function valid(n) {
    var bad = null;
    steps[n].querySelectorAll('input,select,textarea').forEach(function (el) {
      var w = el.closest('.fld,.check'); var v = el.checkValidity();
      if (w) w.classList.toggle('bad', !v);
      if (!v && !bad) bad = el;
    });
    if (bad) { err.textContent = T.required || ''; err.hidden = false; bad.focus(); return false; }
    return true;
  }
  next.addEventListener('click', function () {
    if (valid(cur)) { show(cur + 1); form.scrollIntoView({ behavior: 'smooth', block: 'start' }); }
  });
  back.addEventListener('click', function () { show(cur - 1); });
  form.addEventListener('change', function (ev) { var w = ev.target.closest('.fld,.check'); if (w && ev.target.checkValidity()) w.classList.remove('bad'); });
  form.addEventListener('keydown', function (ev) {
    if (ev.key === 'Enter' && ev.target.tagName === 'INPUT' && cur < steps.length - 1) { ev.preventDefault(); next.click(); }
  });
  form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    if (!valid(cur)) return;
    var d = { lang: form.dataset.lang, elapsed: Date.now() - t0 };
    MULTI.forEach(function (k) { d[k] = []; });
    new FormData(form).forEach(function (v, k) { if (MULTI.indexOf(k) >= 0) d[k].push(v); else d[k] = v; });
    d.professional = form.elements.professional.checked; d.consent = form.elements.consent.checked;
    if (/[?&]test=1\b/.test(location.search)) d.test = true;
    send.disabled = true; var label = send.textContent; send.textContent = T.sending || '…';
    fetch(form.dataset.endpoint, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(d) })
      .then(function (r) { return r.json().then(function (j) { return { s: r.status, j: j }; }); })
      .then(function (r) {
        if (r.j && r.j.ok) {
          form.hidden = true; ok.hidden = false; ok.querySelector('.lf-ref').textContent = r.j.ref;
          ok.scrollIntoView({ behavior: 'smooth', block: 'center' });
        } else {
          if (r.j && r.j.field) {
            var el = form.elements[r.j.field] || form.querySelector('[name="' + r.j.field + '"]');
            if (el) { var node = el.length && !el.tagName ? el[0] : el; var st = node.closest('.step');
              show([].indexOf.call(steps, st)); var w = node.closest('.fld,.check'); if (w) w.classList.add('bad'); node.focus(); }
          }
          throw new Error('rejected');
        }
      })
      .catch(function () { fail.hidden = false; })
      .then(function () { send.disabled = false; send.textContent = label; });
  });
  show(0);
})();
