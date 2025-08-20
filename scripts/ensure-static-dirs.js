import fs from 'fs';
import path from 'path';

// Гарантирует, что _sites/<landing>/static/<landing>/css и js существуют
const sitesDir = path.resolve('./_sites');
fs.readdirSync(sitesDir, { withFileTypes: true })
  .filter((d) => d.isDirectory())
  .forEach((d) => {
    const landing = d.name;
    const staticDir = path.join(sitesDir, landing, 'static', landing);
    const cssDir = path.join(staticDir, 'css');
    const jsDir = path.join(staticDir, 'js');
    fs.mkdirSync(cssDir, { recursive: true });
    fs.mkdirSync(jsDir, { recursive: true });
  });
console.log('[ensure-static-dirs] Все папки для css/js гарантированы');
