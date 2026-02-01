/**
 * Order Create Page JavaScript
 * Handles customer typeahead search and location selection
 */

// Initialize customer data from template
let customers = [];

function initializeOrderCreate(customersData) {
    customers = customersData;

    const customerSearch = document.getElementById('customer-search');
    const customerResults = document.getElementById('customer-results');
    const customerId = document.getElementById('customer-id');

    // Search customers as user types
    customerSearch.addEventListener('input', function () {
        const query = this.value.toLowerCase().trim();
        customerResults.innerHTML = '';

        if (query.length === 0) {
            customerResults.classList.remove('show');
            return;
        }

        const matches = customers.filter(c => c.name.toLowerCase().includes(query));

        if (matches.length === 0) {
            customerResults.innerHTML = '<div class="list-group-item text-muted">No customers found</div>';
            customerResults.classList.add('show');
            return;
        }

        matches.forEach(customer => {
            const item = document.createElement('a');
            item.href = '#';
            item.className = 'list-group-item list-group-item-action';
            item.textContent = customer.name;
            item.onclick = function (e) {
                e.preventDefault();
                selectCustomer(customer);
            };
            customerResults.appendChild(item);
        });

        customerResults.classList.add('show');
    });

    // Hide dropdown when clicking outside
    document.addEventListener('click', function (e) {
        if (!customerSearch.contains(e.target) && !customerResults.contains(e.target)) {
            customerResults.classList.remove('show');
        }
    });

    // Focus search on page load
    customerSearch.focus();
}

function selectCustomer(customer) {
    const customerId = document.getElementById('customer-id');
    const customerSearch = document.getElementById('customer-search');
    const customerResults = document.getElementById('customer-results');

    customerId.value = customer.id;
    customerSearch.value = customer.name;
    customerResults.innerHTML = '';
    customerResults.classList.remove('show');

    // Load locations
    const locationSelect = document.getElementById('location-select');
    locationSelect.innerHTML = '<option value="">Choose a location...</option>';

    customer.locations.forEach(loc => {
        const option = document.createElement('option');
        option.value = loc.id;
        option.textContent = loc.name;
        locationSelect.appendChild(option);
    });

    // Auto-select if only one location
    if (customer.locations.length === 1) {
        locationSelect.value = customer.locations[0].id;
    }

    // Show step 2
    document.getElementById('selected-customer-name').textContent = customer.name;
    document.getElementById('step-1').classList.add('d-none');
    document.getElementById('step-2').classList.remove('d-none');
}
