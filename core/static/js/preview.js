document.addEventListener('DOMContentLoaded', () => {
    const fileList = document.getElementById('file-list');
    const landingName = fileList.dataset.landingName;
    let currentFile = fileList.dataset.currentFile;
    const btn = document.getElementById('save');
    const area = document.getElementById('yaml');
    const status = document.getElementById('status');

    function loadFile(file) {
        status.textContent = 'Загрузка...';
        fetch(`/api/preview/${landingName}/?file=${encodeURIComponent(file)}`)
            .then(res => res.json())
            .then(data => {
                area.value = data.yaml || '';
                status.textContent = '';
            })
            .catch(err => {
                status.textContent = 'Ошибка загрузки: ' + err;
            });
    }

    fileList.querySelectorAll('.file-link').forEach(link => {
        link.addEventListener('click', e => {
            e.preventDefault();
            const file = link.dataset.file;
            fileList.querySelectorAll('.file-link').forEach(x => x.classList.remove('active'));
            link.classList.add('active');
            currentFile = file;
            loadFile(file);
        });
    });

    btn.addEventListener('click', () => {
        status.textContent = 'Сохранение...';
        fetch(`/api/preview/${landingName}/`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({file: currentFile, yaml: area.value})
        })
            .then(res => res.json())
            .then(data => {
                if (data.ok) {
                    status.textContent = 'Сохранено успешно!';
                } else {
                    status.textContent = 'Ошибка: ' + (data.error || 'unknown');
                }
            })
            .catch(err => {
                status.textContent = 'Ошибка запроса: ' + err;
            });
    });
});
