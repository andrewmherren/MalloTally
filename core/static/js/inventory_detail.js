// Inventory Detail Page - Inline Editing

document.addEventListener('DOMContentLoaded', function () {
    const editToggle = document.getElementById('edit-toggle');
    const cancelEdit = document.getElementById('cancel-edit');
    const quantityDisplay = document.getElementById('quantity-display');
    const quantityInput = document.getElementById('quantity-input');
    const priceDisplay = document.getElementById('default_price-display');
    const priceInput = document.getElementById('default_price-input');
    const editActions = document.getElementById('edit-actions');
    const editForm = document.getElementById('inventory-edit-form');

    if (!editToggle) return; // Exit if no edit permission

    let isEditMode = false;

    // Enter edit mode
    editToggle.addEventListener('click', function () {
        isEditMode = true;

        // Hide displays, show inputs
        quantityDisplay.classList.add('d-none');
        quantityInput.classList.remove('d-none');
        priceDisplay.classList.add('d-none');
        priceInput.classList.remove('d-none');

        // Hide edit button, show save/cancel
        editToggle.classList.add('d-none');
        editActions.classList.remove('d-none');

        // Focus on first input
        quantityInput.focus();
    });

    // Cancel edit mode
    cancelEdit.addEventListener('click', function () {
        isEditMode = false;

        // Show displays, hide inputs
        quantityDisplay.classList.remove('d-none');
        quantityInput.classList.add('d-none');
        priceDisplay.classList.remove('d-none');
        priceInput.classList.add('d-none');

        // Show edit button, hide save/cancel
        editToggle.classList.remove('d-none');
        editActions.classList.add('d-none');

        // Reset values
        quantityInput.value = quantityDisplay.textContent.trim();
        priceInput.value = priceDisplay.textContent.replace('$', '').trim();
    });

    // Handle form submission
    editForm.addEventListener('submit', function (e) {
        e.preventDefault();

        const formData = new FormData(editForm);
        const quantity = formData.get('quantity');
        const defaultPrice = formData.get('default_price');

        // Submit the form
        const xhr = new XMLHttpRequest();
        xhr.open('POST', editForm.action || window.location.href);
        xhr.setRequestHeader('X-CSRFToken', document.querySelector('[name=csrfmiddlewaretoken]').value);

        xhr.onload = function () {
            if (xhr.status === 200) {
                // Reload the page to reflect changes
                location.reload();
            }
        };

        xhr.send(formData);
    });
});
