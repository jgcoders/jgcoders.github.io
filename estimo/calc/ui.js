// Wires a calculator page's form to EstimoCalc and renders the result and the breakdown.
(function () {
  'use strict';
  var E = window.EstimoCalc;
  var form = document.getElementById('calc');
  if (!form || !E) return;
  var kind = form.getAttribute('data-calc');
  var lang = document.documentElement.lang === 'pl' ? 'pl' : 'en';
  var out = document.getElementById('result');

  var nf = function (max) { return new Intl.NumberFormat(lang === 'pl' ? 'pl-PL' : 'en-GB', { maximumFractionDigits: max === undefined ? 2 : max }); };
  var f = function (v, max) { return nf(max).format(v); };

  function plPlural(n, one, few, many) {
    if (n === 1) return one;
    var d = n % 10, h = n % 100;
    return d >= 2 && d <= 4 && (h < 12 || h > 14) ? few : many;
  }
  var T = {
    pl: {
      litresOf: function (v) { return f(v) + ' l farby'; },
      walls: function (s) { return 'Ściany ' + f(s.gross) + ' m² − otwory ' + f(s.openings) + ' m² = ' + f(s.net) + ' m²'; },
      ceiling: function (s) { return 'Sufit ' + f(s.area) + ' m²'; },
      paint: function (s) { return f(s.area) + ' m² × ' + s.coats + ' ' + plPlural(s.coats, 'warstwa', 'warstwy', 'warstw') + ' ÷ ' + f(s.coverage) + ' m²/l + ' + f(s.waste, 1) + '% zapasu = ' + f(s.needed) + ' l'; },
      cans: function (s) { return 'Kup ' + canList(s.cans) + ' = ' + f(s.purchased) + ' l (' + f(s.leftover) + ' l zapasu)'; },
      litre: 'l',
      tilesHead: function (r, m) { return r.tiles + ' ' + (m === 'panels' ? plPlural(r.tiles, 'panel', 'panele', 'paneli') : plPlural(r.tiles, 'płytka', 'płytki', 'płytek')); },
      boxesHead: function (n) { return n + ' ' + plPlural(n, 'opakowanie', 'opakowania', 'opakowań'); },
      tilesStep: function (s, m) { return f(s.area) + ' m² + ' + f(s.waste, 1) + '% zapasu ÷ ' + f(s.withJoint, 4) + ' m² (' + (m === 'panels' ? 'panel' : 'płytka z fugą') + ') = ' + s.tiles + ' szt.'; },
      boxesStep: function (s) { return f(s.tilesArea) + ' m² ÷ ' + f(s.boxArea) + ' m² w opakowaniu = ' + s.boxes + ' opak.'; },
      tilesArea: function (r) { return 'To ' + f(r.tilesArea) + ' m² ' + 'materiału.'; },
      volumeHead: function (v) { return f(v, 3) + ' m³'; },
      bagsHead: function (n, kg) { return n + ' ' + plPlural(n, 'worek', 'worki', 'worków') + ' po ' + f(kg) + ' kg'; },
      orderHead: function (v) { return 'Zamów ' + f(v, 3) + ' m³'; },
      volume: function (s) { return f(s.area) + ' m² × ' + f(s.thickness * 100, 1) + ' cm + ' + f(s.waste, 1) + '% zapasu = ' + f(s.volume, 3) + ' m³'; },
      order: function (s) { return f(s.volume, 3) + ' m³ w krokach co ' + f(s.step, 3) + ' m³ = ' + f(s.order, 3) + ' m³'; },
      bagsByWeight: function (s) { return f(s.volume, 3) + ' m³ × ' + f(s.density, 0) + ' kg/m³ = ' + f(s.mass, 0) + ' kg ÷ ' + f(s.bagWeight, 1) + ' kg = ' + s.bags + ' ' + plPlural(s.bags, 'worek', 'worki', 'worków'); },
      bagsByYield: function (s) { return f(s.volume * 1000, 0) + ' l ÷ ' + f(s.bagYield, 1) + ' l z worka = ' + s.bags + ' ' + plPlural(s.bags, 'worek', 'worki', 'worków'); },
      error: 'Uzupełnij zaznaczone pola liczbami większymi od zera.',
      exceed: 'Otwory są większe niż ściany. Sprawdź wymiary.',
      nothing: 'Nie ma czego malować.',
    },
    en: {
      litresOf: function (v) { return f(v) + ' L of paint'; },
      walls: function (s) { return 'Walls ' + f(s.gross) + ' m² − openings ' + f(s.openings) + ' m² = ' + f(s.net) + ' m²'; },
      ceiling: function (s) { return 'Ceiling ' + f(s.area) + ' m²'; },
      paint: function (s) { return f(s.area) + ' m² × ' + s.coats + (s.coats === 1 ? ' coat' : ' coats') + ' ÷ ' + f(s.coverage) + ' m²/L + ' + f(s.waste, 1) + '% spare = ' + f(s.needed) + ' L'; },
      cans: function (s) { return 'Buy ' + canList(s.cans) + ' = ' + f(s.purchased) + ' L (' + f(s.leftover) + ' L spare)'; },
      litre: 'L',
      tilesHead: function (r, m) { return r.tiles + ' ' + (m === 'panels' ? (r.tiles === 1 ? 'board' : 'boards') : (r.tiles === 1 ? 'tile' : 'tiles')); },
      boxesHead: function (n) { return n + (n === 1 ? ' box' : ' boxes'); },
      tilesStep: function (s, m) { return f(s.area) + ' m² + ' + f(s.waste, 1) + '% spare ÷ ' + f(s.withJoint, 4) + ' m² (' + (m === 'panels' ? 'one board' : 'one tile with joint') + ') = ' + s.tiles; },
      boxesStep: function (s) { return f(s.tilesArea) + ' m² ÷ ' + f(s.boxArea) + ' m² per box = ' + s.boxes + (s.boxes === 1 ? ' box' : ' boxes'); },
      tilesArea: function (r) { return 'That is ' + f(r.tilesArea) + ' m² of material.'; },
      volumeHead: function (v) { return f(v, 3) + ' m³'; },
      bagsHead: function (n, kg) { return n + (n === 1 ? ' bag' : ' bags') + ' of ' + f(kg) + ' kg'; },
      orderHead: function (v) { return 'Order ' + f(v, 3) + ' m³'; },
      volume: function (s) { return f(s.area) + ' m² × ' + f(s.thickness * 100, 1) + ' cm + ' + f(s.waste, 1) + '% spare = ' + f(s.volume, 3) + ' m³'; },
      order: function (s) { return f(s.volume, 3) + ' m³ in steps of ' + f(s.step, 3) + ' m³ = ' + f(s.order, 3) + ' m³'; },
      bagsByWeight: function (s) { return f(s.volume, 3) + ' m³ × ' + f(s.density, 0) + ' kg/m³ = ' + f(s.mass, 0) + ' kg ÷ ' + f(s.bagWeight, 1) + ' kg = ' + s.bags + (s.bags === 1 ? ' bag' : ' bags'); },
      bagsByYield: function (s) { return f(s.volume * 1000, 0) + ' L ÷ ' + f(s.bagYield, 1) + ' L per bag = ' + s.bags + (s.bags === 1 ? ' bag' : ' bags'); },
      error: 'Fill in the highlighted fields with numbers above zero.',
      exceed: 'The openings are bigger than the walls. Check the sizes.',
      nothing: 'There is nothing to paint.',
    },
  }[lang];

  function canList(cans) { return cans.map(function (c) { return c.count + ' × ' + f(c.size) + ' ' + T.litre; }).join(' + '); }

  function num(name) {
    var el = form.elements[name];
    if (!el) return NaN;
    var v = String(el.value).trim().replace(/\s/g, '').replace(',', '.');
    return v === '' ? NaN : Number(v);
  }
  function val(name) { var el = form.elements[name]; return el ? (el.type === 'checkbox' ? el.checked : el.value) : null; }
  function checkedValues(name) {
    return Array.prototype.filter.call(form.querySelectorAll('input[name="' + name + '"]'), function (i) { return i.checked; })
      .map(function (i) { return Number(i.value); });
  }

  // Area for tiles and screed: from the room or typed in
  function area() {
    if (val('areaMode') === 'manual') return num('area');
    var l = num('roomLength'), w = num('width');
    return l > 0 && w > 0 ? l * w : NaN;
  }

  function mark(errors) {
    var map = {
      length: 'roomLength', width: 'width', height: 'height', coats: 'coats', coverage: 'coverage', waste: 'waste',
      tileLength: 'tileLength', tileWidth: 'tileWidth', joint: 'joint', boxArea: 'boxArea', thickness: 'thickness',
      orderStep: 'orderStep', bagWeight: 'bagWeight', density: 'density', bagYield: 'bagYield',
    };
    Array.prototype.forEach.call(form.querySelectorAll('.bad'), function (el) { el.classList.remove('bad'); });
    errors.forEach(function (e) {
      var name = map[e];
      if (e === 'area') name = val('areaMode') === 'manual' ? 'area' : null;
      var m = /^opening-(width|height|count)-(\d)$/.exec(e);
      // Opening 0 is the doors, 1 the windows
      if (m) name = { width: ['doorW', 'winW'], height: ['doorH', 'winH'], count: ['doors', 'windows'] }[m[1]][m[2]];
      if (e === 'area' && !name) { ['roomLength', 'width'].forEach(function (n) { if (!(num(n) > 0)) form.elements[n].classList.add('bad'); }); return; }
      if (name && form.elements[name]) form.elements[name].classList.add('bad');
    });
  }

  function render(head, sub, steps, note) {
    out.innerHTML = '';
    var h = document.createElement('div'); h.className = 'big'; h.textContent = head; out.appendChild(h);
    if (sub) { var s = document.createElement('div'); s.className = 'sub2'; s.textContent = sub; out.appendChild(s); }
    var ul = document.createElement('ul'); ul.className = 'steps';
    steps.forEach(function (t) { var li = document.createElement('li'); li.textContent = t; ul.appendChild(li); });
    out.appendChild(ul);
    if (note) { var n = document.createElement('p'); n.className = 'warn'; n.textContent = note; out.appendChild(n); }
  }
  function renderError() { out.innerHTML = '<p class="warn">' + T.error + '</p>'; }

  function run() {
    var r;
    if (kind === 'paint') {
      var openings = [];
      var doors = num('doors'), wins = num('windows');
      if (doors > 0) openings.push({ width: num('doorW'), height: num('doorH'), count: doors });
      else openings.push({ width: 1, height: 1, count: 0 });
      if (wins > 0) openings.push({ width: num('winW'), height: num('winH'), count: wins });
      else openings.push({ width: 1, height: 1, count: 0 });
      r = E.paint({
        room: { length: num('roomLength'), width: num('width'), height: num('height'), openings: openings },
        walls: val('walls'), ceiling: val('ceiling'), coats: num('coats'), coverage: num('coverage'),
        waste: num('waste'), sizes: checkedValues('can'),
      });
      mark(r.errors || []);
      if (r.errors) return renderError();
      var steps = r.steps.map(function (s) { return T[s.type](s); });
      var note = r.warnings.indexOf('openingsExceedWalls') >= 0 ? T.exceed : r.warnings.indexOf('nothing') >= 0 ? T.nothing : '';
      render(T.litresOf(r.needed), r.cans.length ? canList(r.cans) : '', steps, note);
    } else if (kind === 'tiles') {
      var material = val('material');
      var box = num('boxArea');
      r = E.tiles({
        area: area(), tileLength: num('tileLength') / 100, tileWidth: num('tileWidth') / 100,
        joint: material === 'panels' ? 0 : num('joint') / 1000, waste: num('waste'), boxArea: isNaN(box) ? null : box,
      });
      mark(r.errors || []);
      if (r.errors) return renderError();
      render(T.tilesHead(r, material), r.boxes != null ? T.boxesHead(r.boxes) : T.tilesArea(r),
        r.steps.map(function (s) { return s.type === 'tiles' ? T.tilesStep(s, material) : T.boxesStep(s); }), '');
    } else if (kind === 'screed') {
      var mode = val('mode');
      var byYield = val('yieldMode') === 'bag';
      r = E.screed({
        area: area(), thickness: num('thickness') / 100, waste: num('waste'), mode: mode,
        orderStep: num('orderStep'), bagWeight: num('bagWeight'),
        density: byYield ? undefined : num('density'), bagYield: byYield ? num('bagYield') : undefined,
      });
      mark(r.errors || []);
      if (r.errors) return renderError();
      var head = mode === 'readymix' ? T.orderHead(r.order) : T.bagsHead(r.bags, num('bagWeight'));
      render(head, mode === 'readymix' ? '' : T.volumeHead(r.volume), r.steps.map(function (s) { return T[s.type](s); }), '');
    }
  }

  // Show only the fields that apply to the chosen options
  function toggles() {
    Array.prototype.forEach.call(form.querySelectorAll('[data-show]'), function (el) {
      var parts = el.getAttribute('data-show').split('=');
      el.hidden = String(val(parts[0])) !== parts[1];
    });
  }

  // Changing the pattern resets the waste to its usual value, as in the app
  var pattern = form.elements.pattern;
  if (pattern) pattern.addEventListener('change', function () { form.elements.waste.value = E.PATTERN_WASTE[pattern.value]; });
  var material = form.elements.material;
  if (material) material.addEventListener('change', function () {
    var p = material.value === 'panels';
    form.elements.tileLength.value = p ? 120 : 60;
    form.elements.tileWidth.value = p ? 20 : 60;
  });

  form.addEventListener('input', function () { toggles(); run(); });
  form.addEventListener('change', function () { toggles(); run(); });
  form.addEventListener('submit', function (e) { e.preventDefault(); run(); });
  toggles();
  run();
})();
