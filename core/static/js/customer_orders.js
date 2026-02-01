// Customer Orders Filter and Sort Logic
document.addEventListener('DOMContentLoaded', function () {
    const SCROLL_KEY = 'customerOrdersScrollY';
    const savedScrollY = sessionStorage.getItem(SCROLL_KEY);
    if (savedScrollY !== null) {
        window.scrollTo(0, parseInt(savedScrollY, 10));
        sessionStorage.removeItem(SCROLL_KEY);
    }
    const filterInputs = document.querySelectorAll('.orders-filter');
    const statusButton = document.querySelector('.orders-status-button');
    const statusMenu = document.querySelector('.orders-status-menu');
    const statusCheckboxes = document.querySelectorAll('.orders-status-checkbox');
    const locationFilter = document.querySelector('.location-filter');
    let filterTimeout;

    // Initialize status button label
    updateStatusButtonLabel();

    // Handle text filter inputs
    filterInputs.forEach(input => {
        if (input.name === 'order_id') {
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
        }
    });

    // Handle location dropdown change
    if (locationFilter) {
        locationFilter.addEventListener('change', function () {
            applyFilters();
        });
    }

    // Handle status dropdown toggle
    if (statusButton) {
        statusButton.addEventListener('click', function (e) {
            e.stopPropagation();
            const isOpen = statusMenu.classList.contains('open');

            if (isOpen) {
                applyFilters();
            }

            statusMenu.classList.toggle('open');
            statusButton.classList.toggle('open');
        });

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

        // Get sort and order parameters from the current URL
        const currentUrl = new URL(window.location);
        const ordersSort = currentUrl.searchParams.get('orders_sort') || 'updated_at';
        const ordersOrder = currentUrl.searchParams.get('orders_order') || 'desc';

        params.append('orders_sort', ordersSort);
        params.append('orders_order', ordersOrder);

        const pageSize = currentUrl.searchParams.get('page_size');
        if (pageSize) {
            params.append('page_size', pageSize);
        }

        // Get text filter value
        const orderIdInput = document.querySelector('input[name="order_id"]');
        if (orderIdInput && orderIdInput.value.trim()) {
            params.append('order_id', orderIdInput.value.trim());
        }

        // Get location filter value
        const locationValue = locationFilter?.value;
        if (locationValue) {
            params.append('location', locationValue);
        }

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
