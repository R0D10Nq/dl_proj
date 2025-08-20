/**
 * Получает YAML-данные лендинга через API и возвращает JSON.
 * Пример использования:
 *   import { fetchYamlData } from '/static/js/yaml_api.js';
 *   fetchYamlData('mainpage').then(data => console.log(data));
 */
export async function fetchYamlData(landingName) {
    const response = await fetch(`/api/data/${landingName}`);
    if (!response.ok) {
        throw new Error(`Не удалось получить YAML-данные: ${response.status} ${response.statusText}`);
    }
    return response.json();
}
