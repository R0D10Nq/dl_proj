# Команда import_yaml_to_db

Импортирует контент лендинга из YAML-файлов (`data/*.yaml`, `elists.yaml`) в базу данных Django.

---

## Использование

```bash
python manage.py import_yaml_to_db <slug_лендинга> [--data путь_к_папке_data] [--elists путь_к_elists.yaml]
```

- `<slug_лендинга>` — кодовое имя лендинга (например, `mia_clinic__ru`)
- `--data` — путь к папке с блоками (по умолчанию autodetect: `_sites/<slug>/data`)
- `--elists` — путь к файлу elists.yaml (по умолчанию autodetect)

---

## Что делает команда

- Импортирует или создаёт лендинг по slug
- Импортирует все блоки из папки `data/` (каждый *.yaml = отдельный блок)
- Имя файла без .yaml = имя блока (например, `header.yaml` → блок `header`)
- Импортирует списки и элементы списков из `elists.yaml`
- Старые элементы списков очищаются перед импортом
- Если файл elists.yaml не найден — импортируются только блоки
- Логирует прогресс и ошибки

---

## Пример структуры папки data/

```
data/
  header.yaml
  first-screen.yaml
  form.yaml
```

**header.yaml**

```yaml
logo_text: "LOGO TEXT"
phone: "+7 (999) 123-45-67"
menu:
  - label: "Главная"
    url: "/"
  - label: "О нас"
    url: "/about/"
  - label: "Контакты"
    url: "/contacts/"
```

---

## Примечания

- Формат полностью совместим с экспортом через `export_db_to_yaml`.
- Старый режим (data.yaml с dict блоков) больше не поддерживается.
- SEO и изображения пока не импортируются (можно расширить при необходимости).

---