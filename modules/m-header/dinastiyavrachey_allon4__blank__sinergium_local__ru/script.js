'use strict';

export default class Header {
    constructor() {
        this._init();
        this._bind();
    }

    _init() {
        this.$header = $('[data-js="header"]');
        this.$first_screen = $('.header-padding');
        return true;
    }

    _bind() {
        $(window).on('scroll resize', () => {
            this.onScroll();
        });
        this.onScroll();
        return true;
    }

    /**
     * Увеличить/уменьшить шапку
     *
     * @returns {boolean}
     */
    onScroll() {
        this.$first_screen.css({
            'padding-top': this.$header.height(),
        });
    }
}
