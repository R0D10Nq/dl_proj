// Генерирует объект entry для Vite из всех _sites/*/webpack/js/app.js
// Запуск: node scripts/generate-vite-entries.js
const { globSync } = require('glob');
const path = require('path');

const entries = {};
globSync('_sites/*/webpack/js/app.js').forEach(file => {
    const siteName = file.split('/')[1];
    entries[siteName] = path.resolve(__dirname, '..', file);
});
console.log(JSON.stringify(entries, null, 2));
