// Импортируем необходимые функции из Vite и Node.js
import {defineConfig} from "vite"; // Основная функция для конфигурации Vite
import {resolve, join} from "path"; // Утилиты для работы с путями
import {readdirSync, existsSync} from "fs"; // Функции для работы с файловой системой

/**
 * Получает точки входа для всех лендингов из директории _sites
 * Функция сканирует все поддиректории и ищет JS и SCSS файлы
 * @returns {Object} Объект с точками входа для Rollup
 */
// Автоматический поиск всех entry-файлов лендингов через glob
import { globSync } from 'glob';

// Получаем имя лендинга: сначала из переменной окружения (npm/cross-env), потом из аргумента --site= (ручной запуск)
// Это гарантирует работу скрипта и под Windows, и под bash, и при любых способах запуска
const onlySite = process.env.SITE
    || (process.argv.find(arg => arg.startsWith('--site=')) || '').replace('--site=', '')
    || null;

function getLandingEntrypoints() {
    const entries = {};
    // ВНИМАНИЕ: Сборка SCSS через entry работает некорректно (дорабатывается)
    // Появляются лишние JS-заглушки и дублирующиеся CSS-ассеты для каждого SCSS-entry.
    // TODO: Исправить генерацию ассетов и убрать мусорные файлы при доработке конфига.
    // Ищем все app.js и app.scss во всех лендингах (Windows/Unix)
    const jsFiles = globSync(['_sites/*/webpack/js/app.js', '_sites/*/webpack\\js\\app.js']);
    const scssFiles = globSync(['_sites/*/webpack/css/app.scss', '_sites/*/webpack\\css\\app.scss']);

    // Добавляем JS entry для каждого лендинга
    jsFiles.forEach(file => {
        const parts = file.split(/[/\\]/);
        const siteName = parts[1];
        entries[`${siteName}_js`] = resolve(__dirname, file); // Работает корректно
    });
    // Добавляем SCSS entry для каждого лендинга (дорабатывается)
    scssFiles.forEach(file => {
        const parts = file.split(/[/\\]/);
        const siteName = parts[1];
        entries[`${siteName}_css`] = resolve(__dirname, file); // ВНИМАНИЕ: генерируется лишний JS и дублирующийся CSS
    });
    // Отладочный вывод
    console.log('DEBUG entries:', entries);
    if (Object.keys(entries).length === 0) {
        throw new Error('Не найдено ни одной точки входа для сборки лендингов. Проверьте структуру _sites/[site]/webpack/(js|css)/app.(js|scss)');
    }
    return entries;
}

// Пример настройки rollupOptions.output.entryFileNames:
// Для *_js → static/[site]/js/app.js
// Для *_css → static/[site]/css/app.css
// ВНИМАНИЕ: Для SCSS-entry путь генерируется правильно, но Vite создаёт лишние файлы (дорабатывается)
const entryFileNames = chunk => {
    if (chunk.name.endsWith('_js')) {
        const site = chunk.name.replace('_js', '');
        return `${site}/static/${site}/js/app.js`;
    }
    if (chunk.name.endsWith('_css')) {
        const site = chunk.name.replace('_css', '');
        return `${site}/static/${site}/css/app.css`;
    }
    return '[name]/[name].js';
};


// Экспортируем конфигурацию Vite
export default defineConfig({
    root: '.', // Корневая директория проекта

    build: {
        outDir: './_sites', // Собираем прямо в папку _sites
        emptyOutDir: false, // Не очищать _sites, только добавляем новые файлы

        rollupOptions: {
            input: getLandingEntrypoints(), // Используем функцию для получения точек входа

            output: {
                /**
                 * Настраивает имена выходных JS файлов
                 * @param {Object} chunk Информация о текущем чанке
                 * @returns {string} Путь для выходного файла
                 */
                entryFileNames: chunk => {
                    // Для JS-файлов удаляем суффикс _js и кладем в директорию js
                    if (chunk.name.endsWith('_js')) {
                        const name = chunk.name.replace('_js', '');
                        return `${name}/static/${name}/js/app.js`;
                    }
                    return '[name]/[name].js';
                },

                /**
                 * Настраивает имена выходных ассетов (CSS, изображения и т.д.)
                 * @param {Object} chunk Информация о текущем ассете
                 * @returns {string} Путь для выходного файла
                 */
                assetFileNames: chunk => {
                    // Логируем информацию о каждом ассете для отладки
                    console.log('[VITE][ASSET]', chunk.name, '->', chunk);

                    // CSS-файлы
                    if (chunk.name && chunk.name.endsWith('.css')) {
                        const name = chunk.name.replace(/\.css$/, '');
                        return `${name}/static/${name}/css/app.css`;
                    }

                    // Обработка JS-файлов (дополнительная проверка на всякий случай)
                    if (chunk.name && chunk.name.endsWith('_js')) {
                        const name = chunk.name.replace('_js', '');
                        return `${name}/static/${name}/js/app.js`;
                    }

                    // Для остальных ассетов используем стандартный путь
                    return '[name]/[name].[ext]';
                }
            }
        }
    },

    // Настройки сервера разработки
    server: {
        open: false, // Не открывать браузер автоматически
        port: 5173, // Порт для сервера разработки
        strictPort: true // Не пытаться использовать другой порт, если 5173 занят
    },

    // Настройки разрешения путей
    resolve: {
        alias: {
            '@': resolve(__dirname, './') // Создаем алиас @ для корневой директории
        }
    }
});