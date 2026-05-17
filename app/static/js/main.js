document.addEventListener('DOMContentLoaded', () => {
    const toastElList = [].slice.call(document.querySelectorAll('.toast'));
    toastElList.map(toastEl => new bootstrap.Toast(toastEl).show());
});

function toggleTheme() {
    document.body.classList.toggle('dark-theme');
}
