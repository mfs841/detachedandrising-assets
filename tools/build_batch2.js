// Usage: node build_batch.js <batch.json> <repoDir> <batchFolderName>
// Renders every post into <repoDir>/batches/<batchFolderName>/<date>_<time>_<slug>/ and writes manifest.json there.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const [batchFile, repoDir, batchName] = process.argv.slice(2);
const posts = JSON.parse(fs.readFileSync(batchFile, 'utf8'));
const F = path.join(__dirname, 'node_modules/@fontsource');
const font = (p) => 'data:font/woff2;base64,' + fs.readFileSync(path.join(F, p)).toString('base64');
const RAW = 'https://raw.githubusercontent.com/mfs841/detachedandrising-assets/main';

// Schedule: post 2 at 12/1 8:30 PM, then alternating 12:30 / 6:30 PM daily (evening moved from 8:30 on 12/2); post 1 went live 12/1 2:50 PM.
function slot(n) {
  const i = n - 1, day = 17 + Math.floor(i / 2);
  return { d: `2026-12-${String(day).padStart(2, '0')}`, t: i % 2 === 0 ? '12:30' : '18:30' };
}

const css = `
@font-face{font-family:Anton;src:url(${font('anton/files/anton-latin-400-normal.woff2')})}
@font-face{font-family:Inter;font-weight:700;src:url(${font('inter/files/inter-latin-700-normal.woff2')})}
@font-face{font-family:Playfair;font-style:italic;src:url(${font('playfair-display/files/playfair-display-latin-500-italic.woff2')})}
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;height:1350px;background:#000;overflow:hidden}
.s{position:relative;width:1080px;height:1350px;background:#000;color:#fff;display:flex;flex-direction:column;overflow:hidden}
.vig{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 30%,rgba(197,160,89,.10),rgba(0,0,0,0) 60%)}
.grain{position:absolute;inset:0;opacity:.13;mix-blend-mode:screen}
.wm{display:flex;align-items:center;justify-content:center;gap:22px;font-family:Playfair;font-size:30px;color:#C5A059}
.wm i{display:block;width:120px;height:1.5px;background:#C5A059;opacity:.8}
.g{color:#C5A059}
.foot{position:absolute;bottom:56px;left:0;right:0;text-align:center;font-family:Inter;font-weight:700;font-size:22px;letter-spacing:.28em;color:rgba(255,255,255,.55)}
.n{position:absolute;top:60px;right:72px;font-family:Inter;font-weight:700;font-size:22px;letter-spacing:.2em;color:rgba(255,255,255,.35)}
.hook{font-family:Anton;text-transform:uppercase;line-height:1.02;text-align:center}
.hook div{white-space:nowrap}
.body{font-family:Anton;text-transform:uppercase;line-height:1.12;letter-spacing:.01em;text-align:left}
.stack{font-family:Inter;font-weight:700;line-height:1.2;letter-spacing:-.01em;text-align:left}
.stack p{margin:0 0 .55em;color:#8e8e8e}
.stack p.w{color:#fff}
.lab{font-family:Inter;font-weight:700;font-size:26px;letter-spacing:.3em;color:#C5A059;margin-bottom:34px}
`;
const grain = `<svg class="grain" width="1080" height="1350"><filter id="n"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="3" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/></filter><rect width="100%" height="100%" filter="url(#n)"/></svg>`;
const esc = (t) => t.replace(/&/g, '&amp;').replace(/</g, '&lt;');
// gold markup; non-breaking hyphens inside words so Anton never splits "self-respect"
const md = (t) => esc(t).replace(/(\w)-(\w)/g, '$1&#8209;$2').replace(/\*\*(.+?)\*\*/g, '<span class="g">$1</span>');
const plain = (t) => t.replace(/\*\*/g, '');

function slideHtml(kind, content, i, total, img) {
  const last = i === total - 1;
  const foot = last ? '' : '<div class="foot">SWIPE FOR MORE &gt;&gt;</div>';
  const num = `<div class="n">${String(i + 1).padStart(2, '0')} / ${String(total).padStart(2, '0')}</div>`;
  const wm = '<div class="wm"><i></i>detachedandrising<i></i></div>';
  let inner;
  if (kind === 'hook') {
    const lines = content.map((l) => `<div data-max="${l.includes('**') ? 170 : 150}">${md(l)}</div>`).join('');
    inner = img
      ? `<div style="position:absolute;top:0;left:0;width:1080px;height:880px;background:url(${img}) center/cover"></div>
         <div style="position:absolute;top:0;left:0;width:1080px;height:880px;background:linear-gradient(to bottom,rgba(0,0,0,0) 45%,rgba(0,0,0,.55) 72%,#000 100%)"></div>
         <div style="position:absolute;left:0;right:0;bottom:118px;padding:0 64px;display:flex;flex-direction:column;gap:26px">${wm}<div class="hook" id="fit-hook" data-maxh="440">${lines}</div></div>`
      : `<div style="flex:1;display:flex;flex-direction:column;justify-content:center;padding:0 80px;gap:56px">${wm}<div class="hook" id="fit-hook">${lines}</div></div>`;
  } else if (Array.isArray(content)) {
    const ps = content.map((l) => l.startsWith('!') ? `<p class="w">${md(l.slice(1))}</p>` : `<p>${md(l)}</p>`).join('');
    inner = `<div style="flex:1;display:flex;flex-direction:column;justify-content:center;padding:0 96px 60px"><div style="margin-bottom:70px">${wm}</div><div class="stack" id="fit-body" data-max="66">${ps}</div></div>`;
  } else {
    const label = kind === 'standard' ? '<div class="lab">THE STANDARD</div>' : '';
    const handle = last && !content.includes('@detachedandrising') ? '<div style="margin-top:70px;text-align:center;font-family:Inter;font-weight:700;font-size:26px;letter-spacing:.25em;color:rgba(255,255,255,.6)">@DETACHEDANDRISING</div>' : '';
    inner = `<div style="flex:1;display:flex;flex-direction:column;justify-content:center;padding:0 96px 60px"><div style="margin-bottom:70px">${wm}</div>${label}<div class="body" id="fit-body" data-max="${last ? 104 : 84}" style="${last ? 'text-align:center' : ''}">${md(content)}</div>${handle}</div>`;
  }
  return `<!doctype html><html><head><meta charset="utf-8"><style>${css}</style></head><body><div class="s">${img ? '' : '<div class="vig"></div>' + grain}${inner}${img ? grain.replace('class="grain"', 'class="grain" style="opacity:.09"') : ''}${num}${foot}</div></body></html>`;
}

async function fit(page) {
  await page.evaluate(() => {
    // hook: each line as large as possible up to its max, fitting 920px; whole block under 860px tall
    const hook = document.getElementById('fit-hook');
    if (hook) {
      for (const d of hook.children) {
        let s = +d.dataset.max; d.style.fontSize = s + 'px';
        while (d.scrollWidth > 952 && s > 40) { s -= 2; d.style.fontSize = s + 'px'; }
      }
      let k = 1;
      while (hook.offsetHeight > (+hook.dataset.maxh || 860) && k > 0.3) {
        k -= 0.04;
        for (const d of hook.children) d.style.fontSize = Math.floor(parseFloat(d.style.fontSize) * 0.96) + 'px';
      }
    }
    const body = document.getElementById('fit-body');
    if (body) {
      let s = +body.dataset.max; body.style.fontSize = s + 'px';
      while (body.offsetHeight > 760 && s > 48) { s -= 2; body.style.fontSize = s + 'px'; }
    }
  });
}

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
  const manifest = [];
  for (const p of posts) {
    const { d, t } = slot(p.n);
    const folder = `${d}_${t.replace(':', '')}_${p.slug}`;
    const rel = `batches/${batchName}/${folder}`;
    const dir = path.join(repoDir, rel);
    fs.mkdirSync(dir, { recursive: true });
    const seq = [['hook', p.hook], ...p.slides.map((s) => ['body', s]), ['standard', p.standard], ['cta', p.ctaText]];
    const alts = [];
    for (let i = 0; i < seq.length; i++) {
      await page.setContent(slideHtml(seq[i][0], seq[i][1], i, seq.length, i === 0 && p.cover ? 'data:image/jpeg;base64,' + fs.readFileSync(p.cover).toString('base64') : null));
      await page.evaluate(() => document.fonts.ready);
      await fit(page);
      await page.screenshot({ path: path.join(dir, `slide-0${i + 1}.png`) });
      alts.push(seq[i][0] === 'hook' ? plain(p.hook.join(' ')) : (seq[i][0] === 'standard' ? 'The standard: ' : '') + plain(Array.isArray(seq[i][1]) ? seq[i][1].map(l=>l.replace(/^!/,'')).join(' ') : seq[i][1]));
    }
    const dueAt = `${d}T${t}:00-05:00`;
    const meta = { n: p.n, date: dueAt, slug: p.slug, cta: p.cta, hook: plain(p.hook.join(' ')), caption: p.caption,
      slides: alts.map((a, i) => ({ url: `${RAW}/${rel}/slide-0${i + 1}.png`, alt: a })) };
    fs.writeFileSync(path.join(dir, 'post.json'), JSON.stringify(meta, null, 2) + '\n');
    manifest.push({ ...meta, folder: rel });
    console.log(p.n, folder);
  }
  manifest.sort((a, b) => a.date.localeCompare(b.date));
  fs.writeFileSync(path.join(repoDir, 'batches', batchName, 'manifest.json'), JSON.stringify(manifest, null, 2) + '\n');
  await browser.close();
})();
