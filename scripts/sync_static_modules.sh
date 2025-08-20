#!/bin/bash
# Скрипт для автоматического копирования актуальных js/css модулей из build в Django static

set -e

# Пути
SRC_ROOT="static_build"
DST_ROOT="_sites"

# Список лендингов (можно расширять)
LANDINGS=("mia_clinic__ru")

for LANDING in "${LANDINGS[@]}"; do
  SRC_JS="$SRC_ROOT/$LANDING/js"
  DST_JS="$DST_ROOT/$LANDING/static/$LANDING/js"
  SRC_CSS="$SRC_ROOT/$LANDING/css"
  DST_CSS="$DST_ROOT/$LANDING/static/$LANDING/css"

  # Создать папки, если нет
  mkdir -p "$DST_JS"
  mkdir -p "$DST_CSS"

  # Копировать js (с заменой)
  if [ -d "$SRC_JS" ]; then
    cp -v "$SRC_JS"/*.js "$DST_JS"/
  fi
  # Копировать css (с заменой)
  if [ -d "$SRC_CSS" ]; then
    cp -v "$SRC_CSS"/*.css "$DST_CSS"/
  fi

done

# если нужно, можно добавить rm для удаления старых файлов

echo "[sync_static_modules.sh] Все js/css скопированы в Django static."
