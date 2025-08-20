import fs from 'fs';
import path from 'path';
import yaml from 'js-yaml';
import { fileURLToPath } from 'url';

// ESM: определяем __dirname
const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// Путь до корня проекта
const baseDir = path.resolve(__dirname, '..');
const sitesDir = path.join(baseDir, '_sites');
const modulesDir = path.join(baseDir, 'modules');

// Генерация SCSS-файла для каждого лендинга
function generateForLanding(landingName) {
  const yamlPath = path.join(sitesDir, landingName, 'data', 'modules.yaml');
  if (!fs.existsSync(yamlPath)) {
    console.log(`[scss-gen] modules.yaml не найден для ${landingName}`);
    return;
  }
  let modulesList = [];
  try {
    const doc = yaml.load(fs.readFileSync(yamlPath, 'utf8'));
    modulesList = Array.isArray(doc?.modules) ? doc.modules : [];
  } catch (e) {
    console.error(`[scss-gen] Ошибка разбора modules.yaml для ${landingName}:`, e);
  }

  const scssDir = path.join(sitesDir, landingName, 'webpack', 'css');
  fs.mkdirSync(scssDir, { recursive: true });
  const filePath = path.join(scssDir, 'app.scss');
  const importLines = [];

  // Общие стили
  const commonPath = path.join(sitesDir, landingName, 'webpack', '_common.scss');
  if (fs.existsSync(commonPath)) {
    const rel = path.relative(scssDir, commonPath).replace(/\\/g, '/');
    importLines.push(`@use "${rel}" as *;`);
  }

  // Стили модулей
  modulesList.forEach((mod) => {
    const styleFile = path.join(modulesDir, mod, landingName, 'style.scss');
    if (fs.existsSync(styleFile)) {
      const rel = path.relative(scssDir, styleFile).replace(/\\/g, '/');
      importLines.push(`@use "${rel}" as *;`);
    } else {
      console.warn(`[scss-gen] style.scss не найден для модуля ${mod} лендинга ${landingName}`);
    }
  });

  const content = importLines.join('\n') + '\n';
  fs.writeFileSync(filePath, content, 'utf8');
  console.log(`[scss-gen] Сгенерирован ${filePath}`);

  // Копируем изображения модулей в static/<landing>/img
  const staticImgDir = path.join(sitesDir, landingName, 'static', landingName, 'img');
  fs.mkdirSync(staticImgDir, { recursive: true });
  modulesList.forEach((mod) => {
    const imgSrcDir = path.join(modulesDir, mod, landingName, 'images');
    if (fs.existsSync(imgSrcDir)) {
      fs.cpSync(imgSrcDir, staticImgDir, { recursive: true });
      console.log(`[scss-gen] Скопированы изображения модуля ${mod} для ${landingName}`);
    }
  });
}

// Запуск для всех лендингов
fs.readdirSync(sitesDir, { withFileTypes: true })
  .filter((d) => d.isDirectory())
  .forEach((d) => generateForLanding(d.name));
