# Frontend-сборка для платформы лендингов

## Быстрый старт

1. Установи зависимости (один раз):
   ```
   npm install
   ```
2. Для разработки (автосборка и hot reload):
   ```
   npm run dev
   ```
   Откроется сервер Vite на http://localhost:5173

3. Для прод-сборки:
   ```
   npm run build
   ```
   Готовые файлы появятся в ./static_build

## Где писать код?
- Лендинги: _sites/[имя]/static/[имя]/index.js, index.scss
- Модули: modules/[имя]/static/[имя]/имя.js, имя.scss

## Как подключать ассеты в Django-шаблон?
```django
<link rel="stylesheet" href="{% static 'skeleton/index.css' %}">
<script type="module" src="{% static 'skeleton/index.js' %}"></script>
```

---

## Документация и чек-листы
- Для расширения функционала и примеров смотри файлы checklist и usage (implementation_checklist.md, import_yaml_to_db.md, export_db_to_yaml.md)

## Тестирование
- Для фронта: `npm run test` (если есть тесты)
- Для интеграции с Django: запускай сервер и проверяй интеграцию шаблонов, ассетов, SCSS

## Контрибьютинг
- Соблюдай code style (ESLint, Prettier, Stylelint)
- Документируй новые компоненты и функции
- Перед PR — обнови примеры использования и описание модулей

## Примеры типовых сценариев

### Добавление нового фронтенд-модуля
1. Создай директорию в `modules/` и добавь туда JS/SCSS
2. Пропиши точку входа в JS (`_sites/<site>/webpack/js/app.js`)
3. Импортируй стили и скрипты в шаблон
4. Запусти сборку: `npm run build`

---

Vite — быстрый, современный сборщик. Можно использовать любые npm-пакеты, SCSS, PostCSS, TypeScript и т.д.
