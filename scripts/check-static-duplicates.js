// Скрипт для поиска дублей файлов в static-папках лендингов
// Запуск: node scripts/check-static-duplicates.js
const fs = require('fs');
const path = require('path');

const sitesDir = path.join(__dirname, '../_sites');
const seen = new Map();
const duplicates = [];

fs.readdirSync(sitesDir).forEach(site => {
    const staticDir = path.join(sitesDir, site, 'static', site);
    if (fs.existsSync(staticDir)) {
        function walk(dir) {
            fs.readdirSync(dir).forEach(file => {
                const filepath = path.join(dir, file);
                if (fs.statSync(filepath).isDirectory()) {
                    walk(filepath);
                } else {
                    const rel = path.relative(staticDir, filepath);
                    const key = `${site}/${rel}`;
                    if (seen.has(rel)) {
                        duplicates.push({
                            file: rel,
                            sites: [seen.get(rel), site],
                        });
                    } else {
                        seen.set(rel, site);
                    }
                }
            });
        }
        walk(staticDir);
    }
});

if (duplicates.length) {
    console.log('Найдены дубли static-файлов между лендингами:');
    duplicates.forEach(d => {
        console.log(`Файл: ${d.file} в лендингах: ${d.sites.join(', ')}`);
    });
    process.exit(1);
} else {
    console.log('Дублей static-файлов не найдено. Всё чисто!');
}
