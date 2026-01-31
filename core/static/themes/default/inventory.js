/* Inventory Page JavaScript for Default Theme */

document.addEventListener('DOMContentLoaded', function () {
    const filters = document.querySelectorAll('.column-filter');
    let filterTimeout;

    filters.forEach(filter => {
        filter.addEventListener('input', function () {
            clearTimeout(filterTimeout);
            filterTimeout = setTimeout(() => {
                applyFilters();
            }, 500);
        });

        filter.addEventListener('keypress', function (e) {
            if (e.key === 'Enter') {
                e.preventDefault();
                applyFilters();
            }
        });
    });

    function applyFilters() {
        const url = new URL(window.location);
        filters.forEach(filter => {
            if (filter.value) {
                url.searchParams.set(filter.name, filter.value);
            } else {
                url.searchParams.delete(filter.name);
            }
        });
        window.location = url;
    }
});
