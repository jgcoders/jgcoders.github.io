// Estimo material calculators, ported 1:1 from the app
// (shared/feature/calculator/domain: PaintCalculator, TileCalculator, ScreedCalculator, ContainerOptimizer).
// Metres, square metres, cubic metres and litres throughout.
(function (root) {
  'use strict';

  function ceilSafe(v) {
    var tol = 1e-9 * Math.max(1, Math.abs(v));
    return Math.ceil(v - tol);
  }
  function wasteFactor(pct) { return 1 + pct / 100; }
  function ok(v) { return typeof v === 'number' && isFinite(v) && v > 0; }
  function okZero(v) { return typeof v === 'number' && isFinite(v) && v >= 0; }

  function gcd(a, b) { return b === 0 ? a : gcd(b, a % b); }

  // Lowest (leftover + one smallest can per can), then the least leftover. Exact over whole millilitres.
  function chooseCans(neededL, sizesL) {
    var sizesMl = [];
    sizesL.forEach(function (s) { var ml = Math.round(s * 1000); if (sizesMl.indexOf(ml) < 0) sizesMl.push(ml); });
    var neededMl = ceilSafe(neededL * 1000);
    if (neededMl <= 0 || !sizesMl.length) return [];
    var step = sizesMl.reduce(gcd);
    var units = sizesMl.map(function (s) { return s / step; });
    var target = Math.ceil(neededMl / step);
    var smallest = Math.min.apply(null, units);
    var limit = target + Math.max.apply(null, units);
    var INF = Infinity;
    var minCount = new Array(limit + 1).fill(INF), last = new Array(limit + 1).fill(-1);
    minCount[0] = 0;
    for (var t = 1; t <= limit; t++) {
      for (var i = 0; i < units.length; i++) {
        var u = units[i];
        if (u > t || minCount[t - u] === INF) continue;
        var c = minCount[t - u] + 1;
        if (c < minCount[t]) { minCount[t] = c; last[t] = i; }
      }
    }
    var best = -1, bestScore = INF;
    for (var tt = target; tt <= limit; tt++) {
      if (minCount[tt] === INF) continue;
      var score = tt + minCount[tt] * smallest;
      if (score < bestScore) { bestScore = score; best = tt; }
    }
    var counts = units.map(function () { return 0; });
    while (best > 0) { var k = last[best]; counts[k]++; best -= units[k]; }
    return counts
      .map(function (n, i) { return { size: sizesMl[i] / 1000, count: n }; })
      .filter(function (c) { return c.count > 0; })
      .sort(function (a, b) { return b.size - a.size; });
  }

  function room(r) {
    var gross = (r.length + r.width) * r.height * 2;
    var openings = (r.openings || []).reduce(function (s, o) { return s + o.width * o.height * o.count; }, 0);
    return {
      floor: r.length * r.width,
      gross: gross,
      openings: openings,
      walls: Math.max(gross - openings, 0),
      openingsExceedWalls: openings > gross,
    };
  }

  function roomErrors(r) {
    var e = [];
    if (!ok(r.length)) e.push('length');
    if (!ok(r.width)) e.push('width');
    if (r.height !== undefined && !ok(r.height)) e.push('height');
    (r.openings || []).forEach(function (o, i) {
      if (o.count === 0) return;
      if (!ok(o.width)) e.push('opening-width-' + i);
      if (!ok(o.height)) e.push('opening-height-' + i);
      if (!(o.count >= 1)) e.push('opening-count-' + i);
    });
    return e;
  }

  // in: { room:{length,width,height,openings:[{width,height,count}]}, walls, ceiling, coats, coverage, waste, sizes:[L] }
  function paint(inp) {
    var errors = roomErrors(inp.room);
    if (!inp.walls && !inp.ceiling) errors.push('surfaces');
    if (!(inp.coats >= 1) || Math.floor(inp.coats) !== inp.coats) errors.push('coats');
    if (!ok(inp.coverage)) errors.push('coverage');
    if (!inp.sizes || !inp.sizes.length) errors.push('sizes');
    if (!okZero(inp.waste)) errors.push('waste');
    if (errors.length) return { errors: errors };
    var rm = room(inp.room);
    var area = 0, steps = [], warnings = [];
    if (inp.walls) {
      steps.push({ type: 'walls', gross: rm.gross, openings: rm.openings, net: rm.walls });
      if (rm.openingsExceedWalls) warnings.push('openingsExceedWalls');
      area += rm.walls;
    }
    if (inp.ceiling) { steps.push({ type: 'ceiling', area: rm.floor }); area += rm.floor; }
    var needed = area * inp.coats / inp.coverage * wasteFactor(inp.waste);
    steps.push({ type: 'paint', area: area, coats: inp.coats, coverage: inp.coverage, waste: inp.waste, needed: needed });
    var cans = chooseCans(needed, inp.sizes);
    var purchased = cans.reduce(function (s, c) { return s + c.size * c.count; }, 0);
    if (!cans.length) warnings.push('nothing');
    else steps.push({ type: 'cans', cans: cans, purchased: purchased, leftover: purchased - needed });
    return { area: area, needed: needed, cans: cans, purchased: purchased, steps: steps, warnings: warnings };
  }

  var PATTERN_WASTE = { straight: 10, diagonal: 15, herringbone: 20 };

  // in: { area (m²), tileLength, tileWidth, joint (m), waste, boxArea (m² or null) }
  function tiles(inp) {
    var errors = [];
    if (!ok(inp.area)) errors.push('area');
    if (!ok(inp.tileLength)) errors.push('tileLength');
    if (!ok(inp.tileWidth)) errors.push('tileWidth');
    if (!okZero(inp.joint)) errors.push('joint');
    if (inp.boxArea != null && !ok(inp.boxArea)) errors.push('boxArea');
    if (!okZero(inp.waste)) errors.push('waste');
    if (errors.length) return { errors: errors };
    var withJoint = (inp.tileLength + inp.joint) * (inp.tileWidth + inp.joint);
    var tileArea = inp.tileLength * inp.tileWidth;
    var n = inp.area > 0 ? ceilSafe(inp.area * wasteFactor(inp.waste) / withJoint) : 0;
    var steps = [{ type: 'tiles', area: inp.area, waste: inp.waste, withJoint: withJoint, tiles: n }];
    var tilesArea = tileArea * n;
    var boxes = null;
    if (inp.boxArea != null) {
      boxes = ceilSafe(tilesArea / inp.boxArea);
      steps.push({ type: 'boxes', tilesArea: tilesArea, boxArea: inp.boxArea, boxes: boxes });
    }
    return { area: inp.area, tiles: n, tilesArea: tilesArea, tileArea: tileArea, boxes: boxes, steps: steps, warnings: n ? [] : ['nothing'] };
  }

  function roundQuantity(v) { return Math.round(v * 1e6) / 1e6; }

  // in: { area, thickness (m), waste, mode: 'readymix'|'bags', orderStep (m³), bagWeight (kg), density (kg/m³) | bagYield (L) }
  function screed(inp) {
    var errors = [];
    if (!ok(inp.area)) errors.push('area');
    if (!ok(inp.thickness)) errors.push('thickness');
    if (!okZero(inp.waste)) errors.push('waste');
    if (inp.mode === 'readymix') { if (!ok(inp.orderStep)) errors.push('orderStep'); }
    else {
      if (!ok(inp.bagWeight)) errors.push('bagWeight');
      if (inp.bagYield != null) { if (!ok(inp.bagYield)) errors.push('bagYield'); }
      else if (!ok(inp.density)) errors.push('density');
    }
    if (errors.length) return { errors: errors };
    var volume = inp.area * inp.thickness * wasteFactor(inp.waste);
    var steps = [{ type: 'volume', area: inp.area, thickness: inp.thickness, waste: inp.waste, volume: volume }];
    var res = { area: inp.area, volume: volume, order: null, bags: null, mass: null, steps: steps, warnings: [] };
    if (inp.mode === 'readymix') {
      var loads = ceilSafe(volume / inp.orderStep);
      res.order = roundQuantity(inp.orderStep * loads);
      steps.push({ type: 'order', volume: volume, step: inp.orderStep, order: res.order });
    } else if (inp.bagYield != null) {
      res.bags = ceilSafe(volume * 1000 / inp.bagYield);
      steps.push({ type: 'bagsByYield', volume: volume, bagYield: inp.bagYield, bags: res.bags });
    } else {
      res.mass = inp.density * volume;
      res.bags = ceilSafe(res.mass / inp.bagWeight);
      steps.push({ type: 'bagsByWeight', volume: volume, density: inp.density, mass: res.mass, bagWeight: inp.bagWeight, bags: res.bags });
    }
    return res;
  }

  var api = { chooseCans: chooseCans, room: room, paint: paint, tiles: tiles, screed: screed, PATTERN_WASTE: PATTERN_WASTE, ceilSafe: ceilSafe };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.EstimoCalc = api;
})(this);
