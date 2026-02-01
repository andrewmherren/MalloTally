/* Inventory Page JavaScript */

document.addEventListener('DOMContentLoaded', function () {
    // Handle text filters
    const SCROLL_KEY = 'inventoryScrollY';
    const savedScrollY = sessionStorage.getItem(SCROLL_KEY);
    if (savedScrollY !== null) {
        window.scrollTo(0, parseInt(savedScrollY, 10));
        sessionStorage.removeItem(SCROLL_KEY);
    }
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

    // Handle multiselect dropdowns
    const multiselectButtons = document.querySelectorAll('.multiselect-button');

    multiselectButtons.forEach(button => {
        const wrapper = button.closest('.multiselect-wrapper');
        const menu = wrapper.querySelector('.multiselect-menu');
        const checkboxes = menu.querySelectorAll('input[type="checkbox"]');

        // Position menu dynamically
        function positionMenu() {
            const rect = button.getBoundingClientRect();
            menu.style.top = (rect.bottom + window.scrollY) + 'px';
            menu.style.left = (rect.left + window.scrollX) + 'px';
            menu.style.width = rect.width + 'px';
        }

        // Toggle dropdown
        button.addEventListener('click', (e) => {
            e.stopPropagation();
            const isOpen = menu.classList.contains('open');

            // If closing the menu, apply filters
            if (isOpen) {
                applyFilters();
            }

            closeAllMenus();
            if (!isOpen) {
                positionMenu();
                menu.classList.add('open');
                button.classList.add('open');
            }
        });

        // Prevent menu from closing when clicking inside it
        menu.addEventListener('click', (e) => {
            e.stopPropagation();
        });
        menu.addEventListener('mousedown', (e) => {
            e.stopPropagation();
        });

        // Reposition on scroll
        window.addEventListener('scroll', () => {
            if (menu.classList.contains('open')) {
                positionMenu();
            }
        });

        // Handle checkbox changes
        checkboxes.forEach(checkbox => {
            checkbox.addEventListener('click', (e) => {
                e.stopPropagation();
            });
            checkbox.addEventListener('change', () => {
                updateMultiselectLabel(button, checkboxes);
            });
        });

        // Update label on page load
        updateMultiselectLabel(button, checkboxes);
    });

    // Close menus when clicking outside
    document.addEventListener('click', () => {
        const hadOpenMenu = document.querySelector('.multiselect-menu.open') !== null;
        closeAllMenus();
        if (hadOpenMenu) {
            applyFilters();
        }
    });

    function closeAllMenus() {
        document.querySelectorAll('.multiselect-menu').forEach(menu => {
            menu.classList.remove('open');
        });
        document.querySelectorAll('.multiselect-button').forEach(btn => {
            btn.classList.remove('open');
        });
    }

    function updateMultiselectLabel(button, checkboxes) {
        const checked = Array.from(checkboxes).filter(cb => cb.checked);
        const label = button.querySelector('.multiselect-selected-text');

        if (checked.length === 0) {
            const filterType = button.className.match(/(\w+)-multiselect-button/);
            const type = filterType ? filterType[1].charAt(0).toUpperCase() + filterType[1].slice(1) + 's' : 'Items';
            label.textContent = `All ${type}`;
        } else if (checked.length === 1) {
            label.textContent = checked[0].parentElement.querySelector('span').textContent;
        } else {
            label.textContent = `${checked.length} selected`;
        }
    }

    function applyFilters() {
        sessionStorage.setItem(SCROLL_KEY, window.scrollY.toString());
        const url = new URL(window.location);
        url.searchParams.delete('page');

        // Apply text filters
        filters.forEach(filter => {
            if (filter.value) {
                url.searchParams.set(filter.name, filter.value);
            } else {
                url.searchParams.delete(filter.name);
            }
        });

        // Apply multiselect filters
        document.querySelectorAll('.multiselect-wrapper').forEach(wrapper => {
            const checkboxes = wrapper.querySelectorAll('input[type="checkbox"]:checked');
            const filterName = checkboxes[0]?.name;

            if (filterName) {
                const values = Array.from(checkboxes).map(cb => cb.value).join(',');
                if (values) {
                    url.searchParams.set(filterName, values);
                } else {
                    url.searchParams.delete(filterName);
                }
            }
        });

        window.location = url;
    }
});
