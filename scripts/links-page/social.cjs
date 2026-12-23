// Makes the picture that WhatsApp, Instagram messages and the like show with the link: site/links/img/social.jpg.
// Run it only when the top of the page changes: node scripts/links-page/social.cjs (needs Playwright).
const { chromium } = require('playwright');
const path = require('path');

const img = 'file://' + path.resolve(__dirname, '../../site/links/img');
const fonts = 'file://' + path.resolve(__dirname, '../../site/links/fonts');
const icons = ['i-oopscupid', 'i-cloudlock', 'i-merge', 'i-shroomlock', 'i-gemjar'];
const page = `<!doctype html><style>
@font-face { font-family: Gloock; src: url(${fonts}/gloock.woff2); }
* { margin: 0; box-sizing: border-box; }
body { width: 1200px; height: 630px; overflow: hidden; position: relative; background: #050714; color: #fff3e0; font-family: Gloock; }
.sky { position: absolute; inset: 0; background: url(${img}/milkyway.webp) 50% 34% / 1500px auto; }
.stars { position: absolute; inset: 0; background: url(${img}/stars.svg) 0 0 / 900px 1500px; }
.rim { position: absolute; left: 50%; top: 512px; width: 2600px; height: 1300px; margin-left: -1300px; border-radius: 50%; background: linear-gradient(#5f9dff 0, #2a5fd6 14px, #17389a 60px, #101f63 118px); box-shadow: 0 0 0 1.5px rgba(200, 230, 255, .95), 0 -4px 26px 5px rgba(130, 195, 255, .85), 0 -14px 90px 26px rgba(70, 130, 255, .45); }
h1 { position: absolute; left: 70px; top: 62px; font-weight: 400; font-size: 122px; line-height: .96; letter-spacing: -.012em; }
.row { position: absolute; left: 74px; top: 350px; display: flex; gap: 24px; }
.row img { width: 104px; height: 104px; border-radius: 25px; box-shadow: 0 12px 30px rgba(0, 0, 0, .55); }
</style><div class="sky"></div><div class="stars"></div><div class="rim"></div>
<h1>You were going<br>to scroll anyway.</h1>
<div class="row">${icons.map((i) => `<img src="${img}/${i}.webp">`).join('')}</div>`;

(async () => {
  const browser = await chromium.launch();
  const tab = await browser.newPage({ viewport: { width: 1200, height: 630 } });
  const file = path.join(require('os').tmpdir(), 'links-social.html');
  require('fs').writeFileSync(file, page);
  await tab.goto('file://' + file, { waitUntil: 'networkidle' });
  await tab.evaluate(() => document.fonts.ready);
  await tab.screenshot({ path: path.resolve(__dirname, '../../site/links/img/social.jpg'), type: 'jpeg', quality: 86 });
  await browser.close();
})();
