import sharp from 'sharp';
import { readdirSync, mkdirSync, existsSync, statSync } from 'fs';
import { join, extname, basename } from 'path';

function walk(dir, callback) {
  for (const entry of readdirSync(dir)) {
    const fullPath = join(dir, entry);
    if (statSync(fullPath).isDirectory()) {
      walk(fullPath, callback);
    } else {
      callback(fullPath);
    }
  }
}

// Найти все папки images/img внутри modules
function findImageDirs(base) {
  const result = [];
  function recurse(dir) {
    for (const entry of readdirSync(dir, { withFileTypes: true })) {
      if (entry.isDirectory()) {
        if (["images", "img"].includes(entry.name)) {
          result.push(join(dir, entry.name));
        }
        recurse(join(dir, entry.name));
      }
    }
  }
  recurse(base);
  return result;
}

const MODULES_BASE = 'modules';
const STATIC_BASE = '_sites';

const imageDirs = findImageDirs(MODULES_BASE);

for (const imgDir of imageDirs) {
  const files = readdirSync(imgDir);
  // Определяем лендинг по пути (ищем шаблон типа modules/<mod>/<landing>/images)
  const pathParts = imgDir.split(/[\\/]/);
  const mod = pathParts[1];
  const landing = pathParts[2];
  if (!landing) continue;
  const destDir = join(STATIC_BASE, `${landing}/static/${landing}/img`);

  if (!existsSync(destDir)) mkdirSync(destDir, { recursive: true });

  for (const file of files) {
    const ext = extname(file).toLowerCase();
    if (!['.png', '.jpg', '.jpeg'].includes(ext)) continue;
    const srcPath = join(imgDir, file);
    const destPath = join(destDir, basename(file, ext) + '.webp');
    sharp(srcPath)
      .webp({ quality: 90 })
      .toFile(destPath)
      .then(() => console.log(`Преобразовано: ${srcPath} → ${destPath}`))
      .catch(err => console.error(`Ошибка при преобразовании ${srcPath}:`, err));
  }
}
