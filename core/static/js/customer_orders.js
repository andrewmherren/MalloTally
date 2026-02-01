// Customer Orders Filter and Sort Logic
document.addEventListener('DOMContentLoaded', function () {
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
            e.preventDefault();
            statusMenu.classList.toggle('open');
            statusButton.classList.toggle('open');
        });
    }

    // Handle status checkbox changes
    statusCheckboxes.forEach(checkbox => {
        checkbox.addEventListener('change', function () {
            updateStatusButtonLabel();
            applyFilters();
        });
    });

    // Close dropdown when clicking outside
    document.addEventListener('click', function (e) {
        if (statusButton && !statusButton.contains(e.target) && !statusMenu.contains(e.target)) {
            statusMenu.classList.remove('open');
            statusButton.classList.remove('open');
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
        const params = new URLSearchParams();

        // Get sort and order parameters from the current URL
        const currentUrl = new URL(window.location);
        const ordersSort = currentUrl.searchParams.get('orders_sort') || 'updated_at';
        const ordersOrder = currentUrl.searchParams.get('orders_order') || 'desc';

        params.append('orders_sort', ordersSort);
        params.append('orders_order', ordersOrder);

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
