/**
 * Класс FirstScreen
 * Управляет динамикой первого экрана: табы, заголовки, кнопка.
 * Данные табов берёт из data-атрибутов, количество табов не ограничено.
 */
class FirstScreen {
    constructor() {
        this.switcher = document.querySelector('.first-screen__switcher');
        this.toggle = this.switcher.querySelector('.first-screen__switcher-toggle');
        this.labels = Array.from(this.switcher.querySelectorAll('.first-screen__switcher-label'));
        this.title = document.querySelector('.first-screen__title');
        this.subtitle = document.querySelector('.first-screen__subtitle');
        this.cta = document.querySelector('.first-screen__cta');

        this.tabs = this._collectTabs();
        this.activeIdx = 0;

        this.initSwitcher();
        this.initCta();
    }

    _collectTabs() {
        return Array.from(this.switcher.querySelectorAll('[data-tab-index]'))
            .map((labelEl, idx) => {
                return {
                    label: labelEl.textContent.trim(),
                    ...this.tabs[idx] // Используем данные из data-атрибутов
                };
            });
    }

    initSwitcher() {
        this.toggle.addEventListener('click', () => {
            this.activeIdx = (this.activeIdx + 1) % this.tabs.length;
            this.updateSwitcher();
        });
        this.labels.forEach((label, idx) => {
            label.addEventListener('click', () => {
                if (this.activeIdx !== idx) {
                    this.activeIdx = idx;
                    this.updateSwitcher();
                }
            });
        });
        this.updateSwitcher();
    }

    updateSwitcher() {
        this.labels.forEach((label, idx) => {
            label.classList.toggle('first-screen__switcher-label_active', idx === this.activeIdx);
            label.setAttribute('aria-selected', idx === this.activeIdx ? 'true' : 'false');
            label.setAttribute('tabindex', idx === this.activeIdx ? '0' : '-1');
        });
        this.toggle.classList.toggle('first-screen__switcher-toggle_right', this.activeIdx === 1);
        this.title.innerHTML = `${this.tabs[this.activeIdx].title} <span class="first-screen__title_accent">${this.tabs[this.activeIdx].accent}</span>`;
        this.subtitle.innerHTML = `${this.tabs[this.activeIdx].subtitle} <span class="first-screen__subtitle_accent">${this.tabs[this.activeIdx].subtitleAccent}</span>`;
    }

    initCta() {
        if (!this.cta) return;
        this.cta.addEventListener('click', (e) => {
            const form = document.querySelector('#consult');
            if (form) {
                e.preventDefault();
                form.scrollIntoView({behavior: 'smooth'});
            }
        });
    }
}

document.addEventListener('DOMContentLoaded', function () {
    const tabs = document.querySelectorAll('.first-screen__tab');
    const titleMain = document.querySelector('.first-screen__title-main');
    const titleAccent = document.querySelector('.first-screen__title_accent');
    const desc = document.querySelector('.first-screen__desc');
    const imgBraces = document.querySelector('[data-img-braces]');
    const imgAligners = document.querySelector('[data-img-aligners]');

    const states = {
        braces: {
            titleMain: 'Исправим прикус<br>брекетами',
            titleAccent: 'раз<br>и навсегда',
            desc: 'Консультация ортодонта, 3D-диагностика и план лечения<br>от консилиума врачей <span class="first-screen__old-price">7 500 ₽</span> <span class="first-screen__free">БЕСПЛАТНО</span>',
            accentColor: '#4ca6ff',
            showBraces: true
        },
        aligners: {
            titleMain: 'Исправим прикус<br><span style="color:#48e58a">невидимыми элайнерами</span>',
            titleAccent: '',
            desc: 'Консультация ортодонта, 3D-диагностика и план лечения<br>от консилиума врачей <span class="first-screen__old-price">7 500 ₽</span> <span class="first-screen__free">БЕСПЛАТНО</span>',
            accentColor: '#48e58a',
            showBraces: false
        }
    };

    function setState(tab) {
        tabs.forEach(t => t.classList.toggle('first-screen__tab_active', t.dataset.tab === tab));
        if (tab === 'braces') {
            titleMain.innerHTML = states.braces.titleMain;
            titleAccent.innerHTML = states.braces.titleAccent;
            desc.innerHTML = states.braces.desc;
            titleAccent.style.color = states.braces.accentColor;
            imgBraces.style.display = '';
            imgAligners.style.display = 'none';
        } else {
            titleMain.innerHTML = states.aligners.titleMain;
            titleAccent.innerHTML = states.aligners.titleAccent;
            desc.innerHTML = states.aligners.desc;
            titleAccent.style.color = states.aligners.accentColor;
            imgBraces.style.display = 'none';
            imgAligners.style.display = '';
        }
    }

    tabs.forEach(tab => {
        tab.addEventListener('click', () => setState(tab.dataset.tab));
    });

    setState('braces');
});

export default FirstScreen;