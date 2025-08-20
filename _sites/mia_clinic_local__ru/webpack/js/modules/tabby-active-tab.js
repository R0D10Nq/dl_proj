document.addEventListener('tabby', function (e) {
    document.querySelectorAll('.first-screen__tab').forEach(tab => {
        tab.classList.remove('first-screen__tab_active');
    });
    if (e.target && e.target.matches('.first-screen__tab')) {
        e.target.classList.add('first-screen__tab_active');
    }
});
