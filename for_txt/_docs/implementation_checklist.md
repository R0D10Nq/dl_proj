# Implementation Checklist (ТЗ) for Extension Ideas

Ниже — пошаговый чек‑лист задач для поэтапной реализации новых кастомных тегов, фильтров и хелперов.

## 1. Custom Template Tags & Filters
- [x] yaml_get: безопасный фильтр доступа к данным YAML по ключу (возвращает пустую строку, если ключа нет).
- [x] include_block: тег для динамического подключения шаблона по имени (modules/<block>/tpl.html).
- [x] yaml_humanize: фильтр для человекочитаемого вывода булевых, None, чисел.
- [x] yaml_merge: тег для объединения нескольких словарей YAML.
- [x] yaml_to_json: фильтр для преобразования структуры в JSON (для вставки в JS).

## 2. Python Helpers
- [x] validate_yaml: хелпер для валидации структуры YAML по схеме (обязательные поля, типы).
- [x] reload_yaml: автоматический перезагрузчик YAML-файлов без перезапуска сервера (dev-mode).
- [x] find_unused_yaml_keys: утилита для поиска неиспользуемых ключей в YAML (отчёт).

## 3. Frontend Enhancements
- [x] JS helper: динамическая подгрузка YAML-данных по API (fetch + yaml_to_json).
- [x] docgen_yaml: скрипт автогенерации документации по структуре YAML из аннотаций.

## 4. Integration & Support
- [x] generate_changelog: management-command для генерации CHANGELOG из git-логов.
- [x] generate_module_readme: генератор README-шаблона для новых модулей.

## 5. Performance & Caching
- [x] cache_block: тег для кэширования фрагмента шаблона (ключ, таймаут).
- [x] cache_template: фильтр/тег для частичного кэширования шаблонов.
- [x] perf_debug: тег для логирования и отображения времени рендеринга блока.

## 6. SEO & Analytics
- [x] seo_meta: тег для генерации meta-тегов (title, description, Open Graph) из YAML.
- [x] breadcrumb: тег для построения «хлебных крошек» на основе текущего URL.
- [x] url_slugify: фильтр для генерации SEO-friendly slug из строки.

## 7. Image Handling
- [x] responsive_image: тег для генерации <picture> с WebP/AVIF источниками.
- [x] lazy_load: фильтр/тег для добавления loading="lazy" к изображениям.
- [x] srcset_from_yaml: фильтр для формирования srcset на основе настроек YAML.

## 8. Internationalization
- [x] i18n_yaml: тег для перевода полей YAML через django‑i18n.
- [x] date_localize: фильтр для форматирования дат в локали пользователя.

## 9. Content Management Commands
- [x] generate_yaml_schema: management-command для создания JSON-схемы для всех YAML-файлов.
- [x] validate_yaml: command для проверки соответствия YAML этой схеме и выдачи отчёта.
- [x] export_yaml_csv: экспорт содержимого YAML в CSV для аналитики.

## 10. Accessibility (A11Y)
- [x] a11y_attrs: фильтр для автоматического добавления ARIA-атрибутов из YAML.
- [x] sr_only: тег-обёртка для контента, доступного только скрин-ридерам.

---

> _По завершению каждой задачи отметить «[x]» и при необходимости дописать комментарий или ссылку на PR._
