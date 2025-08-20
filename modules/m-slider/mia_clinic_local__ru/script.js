document.addEventListener('DOMContentLoaded', function () {
    const slides = document.querySelectorAll('.m-slider__slide');
    const slidesContainer = document.querySelector('.m-slider__slides');
    const left = document.querySelector('.m-slider__arrow--left');
    const right = document.querySelector('.m-slider__arrow--right');
    let current = 0;

    function showSlide(idx) {
        slidesContainer.style.transform = `translateX(-${idx * 100}%)`;
    }

    left.addEventListener('click', function () {
        current = (current - 1 + slides.length) % slides.length;
        showSlide(current);
    });
    right.addEventListener('click', function () {
        current = (current + 1) % slides.length;
        showSlide(current);
    });

    showSlide(current);
});
