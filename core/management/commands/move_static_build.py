from django.core.management.base import BaseCommand
from pathlib import Path
import shutil
from django.conf import settings


class Command(BaseCommand):
    help = 'Переносит файлы из static_build/<landing> в _sites/<landing>/static/'

    def handle(self, *args, **options):
        base = Path(settings.BASE_DIR)
        sb_dir = base / 'static_build'
        if not sb_dir.exists():
            self.stdout.write(self.style.ERROR('Папка static_build не найдена.'))
            return

        for landing_dir in sb_dir.iterdir():
            if not landing_dir.is_dir():
                continue
            dest = base / '_sites' / landing_dir.name / 'static'
            self.stdout.write(f'Обработка лендинга: {landing_dir.name}')
            dest.mkdir(parents=True, exist_ok=True)

            for src_path in landing_dir.rglob('*'):
                if src_path.is_file():
                    rel_path = src_path.relative_to(landing_dir)
                    target_path = dest / rel_path
                    target_path.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(src_path, target_path)

            self.stdout.write(self.style.SUCCESS(f'Скопированы файлы для {landing_dir.name}'))

        self.stdout.write(self.style.SUCCESS('Перенос статических файлов завершён.'))
