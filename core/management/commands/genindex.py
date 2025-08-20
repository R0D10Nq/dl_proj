from django.core.management.base import BaseCommand
from pathlib import Path
import glob

INDEX_TPL = """# Документация по платформе

## Модули
{modules}

## Лендинги
{landings}
"""

MODULE_TPL = "- [{name}](modules/modules_base/README_{name}.md)"
LANDING_TPL = "- [{name}](_sites/{name}/README.md)"


class Command (BaseCommand):
	help = 'Генерирует index.md с ссылками на все модули и лендинги'
	
	def handle (self, *args, **kwargs):
		modules = []
		for readme in glob.glob ('modules/modules_base/README_*.md'):
			name = Path (readme).stem.replace ('README_', '')
			modules.append (MODULE_TPL.format (name = name))
		landings = []
		for readme in glob.glob ('_sites/*/README.md'):
			name = Path (readme).parent.name
			landings.append (LANDING_TPL.format (name = name))
		out = Path ('index.md')
		out.write_text (INDEX_TPL.format (
			modules = '\n'.join (sorted (modules)),
			landings = '\n'.join (sorted (landings)),
		), encoding = 'utf-8')
		self.stdout.write (self.style.SUCCESS (f'index.md сгенерирован: {out}'))
