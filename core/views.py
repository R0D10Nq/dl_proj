"""
Представления и классы для генерации страниц лендинга.
Контент подтягивается из YAML, шаблоны по BEM.
"""
from django.shortcuts import render
from core.utils import load_landing_data, load_elists, load_all_yaml_data
from django.http import JsonResponse, HttpResponseBadRequest, HttpResponseNotFound, HttpResponseServerError
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST, require_http_methods
from django.views.decorators.cache import cache_page, never_cache
import json
import logging
import os
import importlib.util
from django.conf import settings
from pathlib import Path, PurePosixPath
import yaml
import re

from core.constants import (
    MODULES_DIR,
    TPL_HTML,
    STYLE_SCSS,
    SCRIPT_JS,
)

from core.models import Feedback, Landing, LandingModule


def universal_landing_debug(request):
    import yaml
    from pathlib import Path
    host = request.get_host().split(':')[0]
    print(f"[ОТЛАДКА] Хост: {host}")
    landing_name = host.replace('-', '_').replace('.', '__')
    print(f"[ОТЛАДКА] Имя лендинга: {landing_name}")
    tpl_path = f"{landing_name}/{landing_name}.html"
    tpl_full = os.path.join(
        os.path.dirname(__file__), '..', '_sites', landing_name, 'templates', landing_name, f'{landing_name}.html'
    )
    print(f"[ОТЛАДКА] Путь к шаблону: {tpl_path}")
    print(f"[ОТЛАДКА] Полный путь к шаблону: {tpl_full} существует={os.path.isfile(tpl_full)}")
    if os.path.isfile(tpl_full):
        data = load_all_yaml_data(landing_name)
        modules = []
        modules_yaml = Path(settings.BASE_DIR) / '_sites' / landing_name / 'data' / 'modules.yaml'
        if modules_yaml.exists():
            try:
                with open(modules_yaml, encoding='utf-8') as f:
                    y = yaml.safe_load(f) or {}
                    if isinstance(y, dict) and isinstance(y.get('modules'), list):
                        modules = y['modules']
                    else:
                        print('[ОТЛАДКА] modules.yaml есть, но структура неверна')
            except Exception as e:
                print(f'[ОТЛАДКА] Ошибка чтения modules.yaml: {e}')
        else:
            print('[ОТЛАДКА] modules.yaml не найден, modules будет пустой')
        tpls = [f"../../modules/{m}/{landing_name}/tpl.html" for m in modules]
        context = {**data, 'tpls': tpls, 'modules': modules}
        print(f"[ОТЛАДКА] Рендеринг {tpl_path} с ключами контекста: {list(context.keys())}")
        return render(request, tpl_path, context)
    else:
        print(f"[ОТЛАДКА] Переход на mainpage/mainpage.html")
        return render(request, 'mainpage/mainpage.html', {})



def get_landing_name_from_host (request):
    host = request.get_host ().split (':') [0]  # 'mia-clinic.ru'
    # Преобразуем в имя папки: '-' → '_', '.' → '__'
    landing_name = host.replace ('-', '_').replace ('.', '__')
    return landing_name


def get_existing_landings ():
    """Возвращает список реально существующих лендингов (_sites/<landing>/templates/<landing>/<landing>.html)"""
    base_dir = os.path.join (settings.BASE_DIR, '_sites')
    landings = []
    for name in os.listdir (base_dir):
        tpl = os.path.join (base_dir, name, 'templates', name, f'{name}.html')
        if os.path.isfile (tpl):
            landings.append (name)
    return landings


def svg_placeholder (module_name, target_path):
    svg = f'''<svg width="120" height="80" xmlns="http://www.w3.org/2000/svg">
  <rect width="120" height="80" fill="#eee"/>
  <text x="50%" y="50%" dominant-baseline="middle" text-anchor="middle" fill="#aaa" font-size="16">{module_name}</text>
</svg>'''
    with open (target_path, 'w', encoding = 'utf-8') as f:
        f.write (svg)


def find_module_file (module, landing_name, filename):
    """
    Ищет файл модуля сначала в modules/<module>/<landing_name>/, потом в modules/<module>/mainpage/.
    Возвращает (Path, is_landing_specific: bool)
    """
    base = MODULES_DIR / module
    landing_path = base / landing_name / filename
    if landing_path.exists ():
        return landing_path, True
    mainpage_path = base / 'mainpage' / filename
    return mainpage_path, False


def get_or_create_module_files (module_name, base_dir):
    mainpage_dir = MODULES_DIR / module_name / 'mainpage'
    mainpage_dir.mkdir (parents = True, exist_ok = True)
    info = {'exists': {}, 'files': {}, 'data': {}, 'has_readme': False}
    for fname, default_content in MODULE_REQUIRED_FILES:
        fpath = mainpage_dir / fname
        if fname == 'images':
            if not fpath.exists ():
                fpath.mkdir ()
                info ['exists'] [fname] = False
            else:
                info ['exists'] [fname] = True
            info ['files'] [fname] = fpath
        else:
            if not fpath.exists ():
                with open (fpath, 'w', encoding = 'utf-8') as f:
                    if default_content:
                        f.write (default_content)
                info ['exists'] [fname] = False
            else:
                info ['exists'] [fname] = True
            info ['files'] [fname] = fpath
    # README.md
    readme = mainpage_dir / 'README.md'
    info ['has_readme'] = readme.exists ()
    # Подгружаем data.yaml если есть, с дефолтами
    data_file = mainpage_dir / 'data.yaml'
    if data_file.exists ():
        try:
            with open (data_file, encoding = 'utf-8') as f:
                data = yaml.safe_load (f) or {}
                # Валидация и автозаполнение дефолтами
                for k, v in MODULE_DEFAULTS.items ():
                    if k not in data:
                        data [k] = v
                info ['data'] = data
        except Exception as e:
            info ['data'] = MODULE_DEFAULTS.copy ()
    else:
        info ['data'] = MODULE_DEFAULTS.copy ()
    return info


def load_modules_list(landing_name: str) -> list[str]:
    """Read `_sites/<landing>/data/modules.yaml` and return list of module names.

    If file/structure invalid – returns empty list and logs a warning.
    Only items matching pattern `m-<slug>` are kept.
    """
    logger = logging.getLogger("django.request")
    modules_yaml = Path(settings.BASE_DIR) / "_sites" / landing_name / "data" / "modules.yaml"
    modules: list[str] = []

    if not modules_yaml.exists():
        logger.warning("[модули] лендинг %s: файл modules.yaml не найден", landing_name)
        return modules

    try:
        with open(modules_yaml, encoding="utf-8") as f:
            y = yaml.safe_load(f) or {}
            if isinstance(y, dict) and isinstance(y.get("modules"), list):
                for item in y["modules"]:
                    if isinstance(item, str) and re.match(r"^m-[\w-]+$", item):
                        modules.append(item)
                    else:
                        logger.warning(
                            "[модули] лендинг %s: некорректное имя модуля %s (пропущен)",
                            landing_name,
                            item,
                        )
            else:
                logger.warning("[модули] лендинг %s: неверная структура modules.yaml", landing_name)
    except Exception as exc:
        logger.exception("[модули] лендинг %s: ошибка чтения modules.yaml – %s", landing_name, exc)

    return modules


def log_missing(landing: str, module: str, what: str) -> None:
    logging.getLogger("django.request").warning(
        "[модули] лендинг %s: модуль %s – отсутствует %s", landing, module, what
    )


@cache_page (60)
def universal_landing (request):
    logger = logging.getLogger ("django.request")
    landing_name = get_landing_name_from_host (request)
    base_dir = Path (settings.BASE_DIR) / '_sites' / landing_name
    logger.info (f"[universal_landing] Запрос для хоста: {request.get_host ()} → папка: {landing_name}")
    if not base_dir.exists ():
        logger.warning (f"[universal_landing] Лендинг не найден: {landing_name}, показываем mainpage")
        return render (request, 'mainpage/mainpage.html', {})
    # --- Автозагрузка всех YAML из data/ ---
    context = load_all_yaml_data (landing_name)
    try:
        elists = load_elists (landing_name)
        logger.info (f"[universal_landing] elists.yaml загружен: {bool (elists)}")
    except Exception as e:
        logger.exception (f"[universal_landing] Ошибка загрузки elists: {e}")
        elists = {}
    tpls: list[str] = []
    module_styles: list[str] = []
    module_scripts: list[str] = []

    modules = load_modules_list(landing_name)

    for m in modules:
        base = MODULES_DIR / m / landing_name

        tpl_path = base / TPL_HTML
        if not tpl_path.exists():
            log_missing(landing_name, m, "tpl.html")
            continue  # без tpl модуль не выводим

        # tpl ok -> add
        tpls.append(str(tpl_path.relative_to(MODULES_DIR)))

        # style
        style_path = base / STYLE_SCSS
        if style_path.exists() and style_path.stat().st_size > 0:
            module_styles.append(str(style_path.relative_to(settings.BASE_DIR)))
        else:
            log_missing(landing_name, m, "style.scss")

        # script
        script_path = base / SCRIPT_JS
        if script_path.exists() and script_path.stat().st_size > 0:
            module_scripts.append(str(script_path.relative_to(settings.BASE_DIR)))
        else:
            log_missing(landing_name, m, "script.js")

    context.update ({
        'tpls': tpls,
        'module_styles': module_styles,
        'module_scripts': module_scripts,
        'elists': elists,
    })
    tpl = f'{landing_name}/{landing_name}.html'
    logger.info (f"[universal_landing] Попытка рендера шаблона: {tpl}")
    try:
        response = render (request, tpl, context)
        logger.info (f"[universal_landing] Шаблон успешно отрендерен: {tpl}")
        return response
    except Exception as e:
        logger.exception (f"[universal_landing] Ошибка рендера шаблона {tpl}: {e}")
        return render (request, 'mainpage/mainpage.html', context)


@never_cache
def universal_landing_preview (request, landing_name):
    """Preview-страница.
    При ?edit=true показываем редактор с выбором любого YAML-файла из папки `_sites/<landing>/data/`.
    Если параметр не указан – просто отдаём стандартный лендинг.
    """
    logger = logging.getLogger (__name__)
    if request.GET.get ('edit') != 'true':
        return universal_landing (request)

    data_dir = Path (settings.BASE_DIR) / '_sites' / landing_name / 'data'
    if not data_dir.exists ():
        data_dir.mkdir (parents = True, exist_ok = True)
    # собираем YAML-файлы
    yaml_files = sorted ([p.name for p in data_dir.glob ('*.y*ml')])
    if not yaml_files:
        yaml_files = ['data.yaml']
    current_file = request.GET.get ('file') or ('data.yaml' if 'data.yaml' in yaml_files else yaml_files [0])
    data_path = data_dir / current_file
    try:
        content = data_path.read_text (encoding = 'utf-8')
    except Exception:
        content = ''
    context = {
        'landing_name': landing_name,
        'files': yaml_files,
        'current_file': current_file,
        'yaml': content,
    }
    return render (request, 'preview.html', context)


@csrf_exempt
@require_http_methods (['GET', 'POST'])
def api_preview_save (request, landing_name):
    """API preview
    GET  /api/preview/<landing>/?file=<name>  → {yaml}
    POST /api/preview/<landing>/  JSON {file, yaml}
    """
    logger = logging.getLogger (__name__)
    data_dir = Path (settings.BASE_DIR) / '_sites' / landing_name / 'data'

    if request.method == 'GET':
        file_name = request.GET.get ('file')
        if not file_name:
            return JsonResponse ({'error': 'file param required'}, status = 400)
        path = data_dir / file_name
        if not path.exists ():
            return JsonResponse ({'error': 'not_found'}, status = 404)
        return JsonResponse ({'yaml': path.read_text (encoding = 'utf-8')})

    # POST – сохранить
    try:
        payload = json.loads (request.body)
        file_name = payload.get ('file') or 'data.yaml'
        yaml_content = payload.get ('yaml', '')
        path = data_dir / file_name
        path.parent.mkdir (parents = True, exist_ok = True)
        path.write_text (yaml_content, encoding = 'utf-8')
        # сброс кэшей
        load_all_yaml_data.cache_clear ()
        load_elists.cache_clear ()
        return JsonResponse ({'ok': True})
    except Exception as e:
        logger.exception (f'api_preview_save error: {e}')
        return JsonResponse ({'ok': False, 'error': str (e)}, status = 500)


@cache_page (30)
@require_GET
def api_data (request, landing_name):
    """
    API endpoint: returns all YAML data for given landing as JSON.
    """
    data = load_all_yaml_data (landing_name)
    return JsonResponse (data)


@cache_page (30)
@require_GET
def api_modules (request, landing_name):
    """
    API эндпоинт: возвращает список модулей для данного лендинга в формате JSON.
    """
    logger = logging.getLogger (__name__)
    try:
        # Try DB first
        landing_obj = Landing.objects.filter (name = landing_name).first ()
        if landing_obj:
            lms = LandingModule.objects.filter (landing = landing_obj).select_related ('module').order_by ('order')
            modules = [lm.module.name for lm in lms]
        else:
            data = load_all_yaml_data (landing_name)
            modules = data.get ('modules') or data.get ('data', {}).get ('modules', [])
            if modules is None:
                modules = []
        return JsonResponse ({'modules': modules})
    except Exception as e:
        logger.exception (f'Ошибка в api_modules: {e}')
        return JsonResponse ({'error': str (e)}, status = 500)


@csrf_exempt
def api_feedback (request):
    logger = logging.getLogger (__name__)
    if request.method != 'POST':
        return HttpResponseBadRequest ('Только POST-запросы разрешены')
    try:
        data = json.loads (request.body)
        logger.info (f'Обратная связь получена: {data}')
        # Сохранение в БД
        landing_obj = None
        landing_name = data.get ('landing')
        if landing_name:
            landing_obj = Landing.objects.filter (name = landing_name).first ()
        Feedback.objects.create (
            name = data.get ('name', ''),
            email = data.get ('email', ''),
            message = data.get ('message', ''),
            landing = landing_obj
        )
        return JsonResponse ({'ok': True})
    except Exception as e:
        logger.error (f'Ошибка при получении обратной связи: {e}')
        return JsonResponse ({'ok': False, 'error': f'Ошибка: {str (e)}'}, status = 400)
