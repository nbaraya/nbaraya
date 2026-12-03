// Fetch official pages with Playwright (Chromium) and save visible text snapshots.
// Usage: node opp_service_clinical_fetch.js urls.txt outdir
// urls.txt lines: key<TAB>url
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');
(async () => {
  const [, , listFile, outDir] = process.argv;
  const lines = fs.readFileSync(listFile, 'utf8').split('\n').filter(l => l.trim() && !l.startsWith('#'));
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ ignoreHTTPSErrors: false, userAgent: 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36' });
  const work = lines.map(l => l.split('\t'));
  const N = 5;
  let i = 0;
  async function worker() {
    while (i < work.length) {
      const [key, url] = work[i++];
      const page = await ctx.newPage();
      let status = 'ERR', text = '', final = url, title = '';
      try {
        const resp = await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 45000 });
        await page.waitForTimeout(3500);
        status = resp ? resp.status() : 'none';
        final = page.url();
        title = await page.title();
        text = await page.evaluate((m) => { if (!document.body) return ''; if (m === 'all') { document.querySelectorAll('script,style,noscript').forEach(e => e.remove()); return document.body.textContent.replace(/[ \t]+/g, ' ').replace(/\n\s*\n+/g, '\n'); } return document.body.innerText; }, process.env.MODE || '');
      } catch (e) { text = 'ERROR: ' + e.message; }
      fs.writeFileSync(path.join(outDir, key + '.txt'), `URL: ${url}\nFINAL: ${final}\nSTATUS: ${status}\nTITLE: ${title}\n\n${text}`);
      console.log(`${key}\t${status}\t${text.length}\t${final}\t${title.slice(0,80)}`);
      await page.close();
    }
  }
  await Promise.all(Array.from({ length: N }, worker));
  await browser.close();
})();
