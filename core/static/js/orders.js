// Orders List Filter Logic
document.addEventListener('DOMContentLoaded', function () {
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

        // Get sort and order parameters
        const sortLink = document.querySelector('.sort-link');
        if (sortLink && sortLink.href) {
            const url = new URL(sortLink.href);
            const sort = url.searchParams.get('sort');
            const order = url.searchParams.get('order');
            if (sort) params.append('sort', sort);
            if (order) params.append('order', order);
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
