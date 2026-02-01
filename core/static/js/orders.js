// Orders List Filter Logic
document.addEventListener('DOMContentLoaded', function () {
    const SCROLL_KEY = 'ordersScrollY';
    const savedScrollY = sessionStorage.getItem(SCROLL_KEY);
    if (savedScrollY !== null) {
        window.scrollTo(0, parseInt(savedScrollY, 10));
        sessionStorage.removeItem(SCROLL_KEY);
    }
    const filterInputs = document.querySelectorAll('.column-filter');
    const statusButton = document.querySelector('.status-multiselect-button');
    const statusMenu = document.querySelector('.status-multiselect-menu');
    const statusCheckboxes = document.querySelectorAll('.status-option input[type="checkbox"]');
    let filterTimeout;

    // Initialize status button label
    updateStatusButtonLabel();

    // Handle text filter inputs
    filterInputs.forEach(input => {
        input.addEventListener('input', function () {
            clearTimeout(filterTimeout);
            filterTimeout = setTimeout(() => {
                applyFilters();
            }, 500);
        });

        input.addEventListener('keypress', function (e) {
            if (e.key === 'Enter') {
                clearTimeout(filterTimeout);
                applyFilters();
            }
        });
    });

    // Handle status dropdown toggle
    if (statusButton) {
        statusButton.addEventListener('click', function (e) {
            e.stopPropagation();
            const isOpen = statusMenu.classList.contains('open');

            // If closing the menu, apply filters
            if (isOpen) {
                applyFilters();
            }

            statusMenu.classList.toggle('open');
            statusButton.classList.toggle('open');
        });

        // Prevent menu from closing when clicking inside it
        statusMenu.addEventListener('click', function (e) {
            e.stopPropagation();
        });
    }

    // Handle status checkbox changes
    statusCheckboxes.forEach(checkbox => {
        checkbox.addEventListener('change', function () {
            updateStatusButtonLabel();
        });
    });

    // Close dropdown when clicking outside
    document.addEventListener('click', function (e) {
        if (statusButton && !statusButton.contains(e.target) && !statusMenu.contains(e.target)) {
            const wasOpen = statusMenu.classList.contains('open');
            statusMenu.classList.remove('open');
            statusButton.classList.remove('open');

            // Apply filters when closing via outside click
            if (wasOpen) {
                applyFilters();
            }
        }
    });

    function updateStatusButtonLabel() {
        const checkedCount = Array.from(statusCheckboxes).filter(cb => cb.checked).length;
        const totalCount = statusCheckboxes.length;

        if (checkedCount === 0) {
            document.querySelector('.status-selected-text').textContent = 'All Statuses';
        } else if (checkedCount === totalCount) {
            document.querySelector('.status-selected-text').textContent = 'All Statuses';
        } else {
            document.querySelector('.status-selected-text').textContent = `${checkedCount} selected`;
        }
    }

    function applyFilters() {
        sessionStorage.setItem(SCROLL_KEY, window.scrollY.toString());
        const params = new URLSearchParams();
        const currentUrl = new URL(window.location.href);

        // Get sort and order parameters
        const sortLink = document.querySelector('.sort-link');
        if (sortLink && sortLink.href) {
            const url = new URL(sortLink.href);
            const sort = url.searchParams.get('sort');
            const order = url.searchParams.get('order');
            if (sort) params.append('sort', sort);
            if (order) params.append('order', order);
        }

        const pageSize = currentUrl.searchParams.get('page_size');
        if (pageSize) {
            params.append('page_size', pageSize);
        }

        // Get text filter values
        filterInputs.forEach(input => {
            const value = input.value.trim();
            if (value) {
                params.append(input.name, value);
            }
        });

        // Get status checkbox values (comma-separated)
        const checkedStatuses = Array.from(statusCheckboxes)
            .filter(cb => cb.checked)
            .map(cb => cb.value)
            .join(',');
        if (checkedStatuses) {
            params.append('status', checkedStatuses);
        }

        // Update URL
        const newUrl = `?${params.toString()}`;
        window.location.href = newUrl;
    }
});
