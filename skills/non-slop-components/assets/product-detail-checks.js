// Product-detail check script (the "roteiro") for the recipe
// references/product-detail.md.
// Usage: node product-detail-checks.js <html> <width> <height>
// Read-only: opens the page, measures, walks the keyboard, exercises the
// modal's close paths if a dialog exists. Never writes to the page file.
// Requires puppeteer-core (npm i puppeteer-core) and a local Chromium or
// Edge; adjust the EDGE path below if yours differs.
const puppeteer = require('puppeteer-core');
const path = require('path');
const EDGE = 'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

(async () => {
  const [htmlPath, w, h] = process.argv.slice(2);
  if (!htmlPath || !w || !h) {
    console.error('usage: node product-detail-checks.js <html> <width> <height>');
    process.exit(2);
  }
  const browser = await puppeteer.launch({
    executablePath: EDGE, headless: true, args: ['--no-sandbox', '--disable-gpu'],
  });
  const page = await browser.newPage();
  await page.setViewport({ width: Number(w), height: Number(h) });
  const url = 'file:///' + path.resolve(htmlPath).replace(/\\/g, '/');
  await page.goto(url, { waitUntil: 'networkidle2', timeout: 20000 }).catch(() => {});
  await sleep(600);

  const out = { file: path.basename(path.dirname(htmlPath)), viewport: `${w}x${h}` };

  // 1. horizontal overflow
  out.overflow = await page.evaluate(() => ({
    scrollWidth: document.documentElement.scrollWidth,
    innerWidth: window.innerWidth,
    has: document.documentElement.scrollWidth > window.innerWidth,
  }));

  // 2. primary action: visible, in first viewport, height
  out.primary = await page.evaluate(() => {
    const els = [...document.querySelectorAll('[data-primary],a[href*="wa.me"]')]
      .filter((el) => el.offsetParent !== null);
    return els.map((el) => {
      const r = el.getBoundingClientRect();
      return { label: (el.innerText || el.getAttribute('aria-label') || '').trim().slice(0, 30),
        h: Math.round(r.height), y: Math.round(r.y),
        inFirstViewport: r.y >= 0 && r.y < window.innerHeight };
    });
  });

  // 3. touch targets at this width: any visible control under 44px
  out.smallTargets = await page.evaluate(() =>
    [...document.querySelectorAll('a,button,input[type=radio]')]
      .filter((el) => el.offsetParent !== null)
      .map((el) => ({ el: el.tagName.toLowerCase() + ':' + (el.innerText || el.getAttribute('aria-label') || el.name || '').trim().slice(0, 24), h: Math.round(el.getBoundingClientRect().height) }))
      .filter((x) => x.h > 0 && x.h < 44)
  );

  // 4. contrast of key text pairs (WCAG ratio vs effective background)
  out.contrast = {};
  for (const sel of ['[data-check=price]', 'h1', '[data-check=availability]', '.crumb', 'p']) {
    out.contrast[sel] = await page.evaluate((sel) => {
      const el = document.querySelector(sel);
      if (!el) return null;
      const lum = (r, g, b) => { const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b); };
      const parse = (s) => { const m = s.match(/rgba?\(([\d.]+),\s*([\d.]+),\s*([\d.]+)(?:,\s*([\d.]+))?\)/); return m ? { r: +m[1], g: +m[2], b: +m[3], a: m[4] === undefined ? 1 : +m[4] } : null; };
      const el2 = el; let n = el2; const layers = []; const fg = parse(getComputedStyle(el2).color);
      while (n && n !== document.documentElement) { const c = parse(getComputedStyle(n).backgroundColor); if (c && c.a > 0) { layers.push(c); if (c.a >= 1) break; } n = n.parentElement; }
      if (!layers.length || layers[layers.length - 1].a < 1) layers.push({ r: 255, g: 255, b: 255, a: 1 });
      let bg = layers[layers.length - 1];
      for (let i = layers.length - 2; i >= 0; i--) { const t = layers[i]; bg = { r: t.r * t.a + bg.r * (1 - t.a), g: t.g * t.a + bg.g * (1 - t.a), b: t.b * t.a + bg.b * (1 - t.a) }; }
      const L1 = lum(fg.r, fg.g, fg.b), L2 = lum(bg.r, bg.g, bg.b);
      const sample = (el2.innerText || '').trim().replace(/\s+/g, ' ').slice(0, 34);
      return { sample, ratio: Math.round(((Math.max(L1, L2) + 0.05) / (Math.min(L1, L2) + 0.05)) * 100) / 100 };
    }, sel);
  }

  // 5. state in words
  out.availabilityText = await page.evaluate(() => {
    const el = document.querySelector('[data-check=availability]');
    return el ? el.innerText.trim() : null;
  });

  // 6. keyboard page walk (compact tabmap)
  const stops = [];
  for (let i = 1; i <= 30; i++) {
    await page.keyboard.press('Tab');
    const s = await page.evaluate(() => {
      const el = document.activeElement;
      if (!el || el === document.body) return { body: true };
      const r = el.getBoundingClientRect();
      return { tag: el.tagName.toLowerCase(),
        label: (el.innerText || el.getAttribute('aria-label') || '').trim().replace(/\s+/g, ' ').slice(0, 30),
        fv: el.matches(':focus-visible'),
        outline: getComputedStyle(el).outlineStyle !== 'none',
        x: Math.round(r.x), y: Math.round(r.y) };
    });
    if (s.body) { stops.push({ n: i, note: 'focus left the page' }); break; }
    const f = stops[0];
    if (f && !f.body && s.tag === f.tag && s.label === f.label && s.x === f.x) break;
    stops.push({ n: i, ...s });
  }
  out.walk = { stops,
    allFocusVisible: stops.every((s) => s.body || s.note || s.fv),
    allOutlined: stops.every((s) => s.body || s.note || s.outline),
    unlabeled: stops.filter((s) => !s.body && !s.note && !s.label).length };

  // 7. modal containment: only when a dialog exists
  const hasModal = await page.$('[role="dialog"]');
  if (!hasModal) {
    out.modal = { present: false, note: 'no dialog in page — containment pass untested' };
  } else {
    await page.evaluate(() => {
      const t = [...document.querySelectorAll('[data-primary]')].find((el) => el.offsetParent !== null);
      t.setAttribute('data-was-trigger', '1'); t.click();
    });
    await sleep(150);
    const res = { present: true, paths: {} };
    res.containedOnOpen = await page.evaluate(() => {
      const d = document.querySelector('[role="dialog"]');
      return !document.getElementById('modal').hidden && d.contains(document.activeElement);
    });
    const path = async (name, act) => {
      await page.evaluate(() => { document.getElementById('modal').hidden = true; });
      await page.evaluate(() => { document.querySelector('[data-was-trigger]').click(); });
      await sleep(120);
      await act(); await sleep(150);
      res.paths[name] = await page.evaluate(() => ({
        closed: document.getElementById('modal').hidden,
        focusOnTrigger: document.activeElement && document.activeElement.hasAttribute('data-was-trigger'),
      }));
    };
    await path('esc', async () => { await page.keyboard.press('Escape'); });
    await path('close_button', async () => { await page.click('[data-close="x"]'); });
    await path('backdrop', async () => { await page.mouse.click(4, 4); });
    await path('explicit_action', async () => { await page.click('[data-close="action"]'); });
    await page.evaluate(() => { document.querySelector('[data-was-trigger]').click(); });
    await sleep(120);
    await page.keyboard.press('Tab'); await page.keyboard.press('Tab');
    await page.keyboard.down('Shift'); await page.keyboard.press('Tab'); await page.keyboard.up('Shift');
    await page.keyboard.down('Shift'); await page.keyboard.press('Tab'); await page.keyboard.up('Shift');
    res.trapKeepsFocusInside = await page.evaluate(() => document.querySelector('[role="dialog"]').contains(document.activeElement));
    await page.keyboard.press('Escape'); await sleep(100);
    out.modal = res;
  }

  // 8. motion: transition durations, then emulated reduced-motion
  out.motion = await page.evaluate(() => {
    const els = [...document.querySelectorAll('a,button,[role=button],.stage svg,.opt label,.cta')]
      .filter((el) => el.offsetParent !== null);
    const ds = els.flatMap((el) => (getComputedStyle(el).transitionDuration || '0s').split(','))
      .map((v) => parseFloat(v) * 1000).filter((v) => v > 0);
    return { sampled: els.length, durationsMs: [...new Set(ds)], max: ds.length ? Math.max(...ds) : 0 };
  });
  await page.emulateMediaFeatures([{ name: 'prefers-reduced-motion', value: 'reduce' }]);
  await page.reload({ waitUntil: 'networkidle2', timeout: 20000 }).catch(() => {});
  out.reducedMotion = await page.evaluate(() => {
    const el = document.querySelector('.views button')
      || [...document.querySelectorAll('a,button')].find((x) => x.offsetParent !== null);
    if (!el) return null;
    const vals = (getComputedStyle(el).transitionDuration || '').split(',')
      .map((v) => parseFloat(v));
    return vals.every((v) => v === 0) ? true : vals;
  });

  console.log(JSON.stringify(out));
  await browser.close();
})().catch((e) => { console.error('ERR', e.message); process.exit(1); });
