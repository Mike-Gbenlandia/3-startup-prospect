import fs from 'fs';
import { runFirecrawlTool } from '../scripts/fc.ts';

function sleep(ms: number) {
  return new Promise((res) => setTimeout(res, ms));
}

async function main() {
  const sampleData = JSON.parse(fs.readFileSync('evidence/phase6/sample_15.json', 'utf8'));
  const results: any[] = [];

  for (let i = 0; i < sampleData.samples.length; i++) {
    const item = sampleData.samples[i];
    const slug = item.slug;
    const urls = [item.primary_funding_url, ...(item.backup_funding_urls || [])].filter(
      (u: string) => u && u.startsWith('http')
    );

    let chosenUrl = urls[0];
    let scrapeRes: any = null;

    for (let j = 0; j < urls.length; j++) {
      const url = urls[j];
      const suffix = j === 0 ? '' : `_alt${j}`;
      const jsonOut = `evidence/phase6/verify_${slug}${suffix}.json`;
      const mdOut = `evidence/phase6/verify_${slug}${suffix}.md`;
      scrapeRes = await runFirecrawlTool({
        tool: 'scrape',
        endpoint: '/scrape',
        method: 'POST',
        body: { url, formats: ['markdown'], onlyMainContent: false },
        outPath: jsonOut,
        markdownOutPath: mdOut,
      });
      chosenUrl = url;
      const mdLen = scrapeRes.json?.data?.markdown?.length || 0;
      console.log(
        `[${i + 1}/15] ${slug} (${url}) -> HTTP ${scrapeRes.status} outcome=${scrapeRes.outcome} mdLen=${mdLen} credits=${scrapeRes.credits}`
      );
      if (scrapeRes.ok && mdLen > 100) {
        break;
      }
      if (j + 1 < urls.length) {
        await sleep(6800);
      }
    }

    results.push({
      slug,
      url: chosenUrl,
      status: scrapeRes?.status,
      outcome: scrapeRes?.outcome,
      credits: scrapeRes?.credits,
      mdLength: scrapeRes?.json?.data?.markdown?.length || 0,
    });

    if (i + 1 < sampleData.samples.length) {
      await sleep(6800);
    }
  }

  fs.writeFileSync('evidence/phase6/rescrape_summary.json', JSON.stringify(results, null, 2) + '\n', 'utf8');
  console.log('Done re-scraping 15 sampled funding sources.');
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
