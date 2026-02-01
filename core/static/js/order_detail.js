/**
 * Order detail page interactions
 */

/**
 * Handle inventory selection change - auto-populate price from customer history or default
 */
function onInventoryChange() {
    const inventorySelect = document.getElementById('add-inventory-select');
    const inventoryId = inventorySelect.value;
    const priceInput = document.getElementById('add-price-input');
    const selectedOption = inventorySelect.options[inventorySelect.selectedIndex];

    if (!inventoryId) {
        priceInput.value = '';
        updateAddBundleTotal(0, 0);
        validateAddItemForm();
        return;
    }

    // Check if we have a customer purchase history for this item
    if (customerPriceHistory[inventoryId]) {
        priceInput.value = customerPriceHistory[inventoryId];
    } else {
        // Fall back to item's default price
        const defaultPrice = selectedOption.getAttribute('data-price');
        priceInput.value = defaultPrice || '';
    }

    const bundle = parseFloat(selectedOption.getAttribute('data-bundle')) || 0;
    const quantity = parseInt(document.getElementById('add-quantity-input').value, 10) || 0;
    updateAddBundleTotal(bundle, quantity);

    validateAddItemForm();
}

/**
 * Update bundle/total display for add row
 */
function updateAddBundleTotal(bundle, quantity) {
    const bundleTotalDisplay = document.querySelector('#add-item-row .bundle-total-display');
    if (!bundleTotalDisplay) return;
    const total = bundle * quantity;
    bundleTotalDisplay.textContent = `${bundle.toFixed(1)}/${total.toFixed(1)}`;
}

/**
 * Validate the add item form and update subtotal display
 */
function validateAddItemForm() {
    const inventorySelect = document.getElementById('add-inventory-select');
    const quantityInput = document.getElementById('add-quantity-input');
    const priceInput = document.getElementById('add-price-input');
    const submitBtn = document.getElementById('add-item-submit');
    const subtotalDisplay = document.getElementById('add-subtotal-display');

    const hasInventory = inventorySelect.value.trim() !== '';
    const hasQuantity = quantityInput.value && parseInt(quantityInput.value) > 0;
    const hasPrice = priceInput.value && parseFloat(priceInput.value) >= 0;

    // Enable submit button only if all fields are filled
    submitBtn.disabled = !(hasInventory && hasQuantity && hasPrice);

    // Update bundle/total display
    const selectedOption = inventorySelect.options[inventorySelect.selectedIndex];
    const bundle = selectedOption ? parseFloat(selectedOption.getAttribute('data-bundle')) || 0 : 0;
    const quantity = hasQuantity ? parseInt(quantityInput.value, 10) : 0;
    updateAddBundleTotal(bundle, quantity);

    // Update subtotal display
    if (hasQuantity && hasPrice) {
        const subtotal = parseFloat(quantityInput.value) * parseFloat(priceInput.value);
        subtotalDisplay.textContent = `$${subtotal.toFixed(2)}`;
    } else {
        subtotalDisplay.textContent = '$0.00';
    }
}

/**
 * Submit the inline add item form
 */
function submitInlineAddItem() {
    const inventorySelect = document.getElementById('add-inventory-select');
    const quantityInput = document.getElementById('add-quantity-input');
    const priceInput = document.getElementById('add-price-input');

    const inventoryId = inventorySelect.value;
    const quantity = parseInt(quantityInput.value);
    const unitPrice = parseFloat(priceInput.value);

    if (!inventoryId || !quantity || unitPrice === null) {
        alert('Please fill out all fields');
        return;
    }

    fetch(`/orders/${orderId}/item/add/`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': csrfToken
        },
        body: JSON.stringify({
            inventory_id: inventoryId,
            quantity: quantity,
            unit_price: unitPrice
        })
    })
        .then(response => response.json())
        .then(data => {
            if (data.ok) {
                const item = data.data.item;
                const tbody = document.getElementById('items-tbody');
                const addItemRow = document.getElementById('add-item-row');

                // Create new item row
                const newRow = buildItemRow(item);

                // Insert the new row before the add-item-row
                tbody.insertBefore(newRow, addItemRow);

                // Reset the form
                inventorySelect.value = '';
                quantityInput.value = '1';
                priceInput.value = '';
                validateAddItemForm();

                // Update order totals
                updateOrderTotal(data.data.order_total);
            } else {
                alert(`Error: ${data.error}`);
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('An error occurred while adding the item');
        });
}

function updateItem(itemId, data) {
    const payload = { ...data };

    fetch(`/orders/${orderId}/item/${itemId}/update/`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': csrfToken
        },
        body: JSON.stringify(payload)
    })
        .then(response => response.json())
        .then(data => {
            if (data.ok) {
                const item = data.data.item;
                const row = document.getElementById(`item-${itemId}`);
                const updatedRow = buildItemRow(item);
                row.replaceWith(updatedRow);

                // Update order totals
                updateOrderTotal(data.data.order_total);
            } else {
                alert(`Error: ${data.error}`);
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('An error occurred while updating the item');
        });
}

function formatBundleTotal(item) {
    const bundle = Number(item.inventory.bundle_square_footage || 0);
    const total = bundle * Number(item.quantity || 0);
    return `${bundle.toFixed(1)}/${total.toFixed(1)}`;
}

function buildItemRow(item) {
    const row = document.createElement('tr');
    row.id = `item-${item.id}`;
    row.dataset.inventoryId = item.inventory.id;

    row.innerHTML = `
        <td>
            <div class="item-display">
                <div class="item-name">${item.inventory.type} - ${item.inventory.grade}</div>
                <div class="item-variant">Color: ${item.inventory.color} Width: ${item.inventory.width}</div>
            </div>
            ${canEditOrderItem ? `
            <div class="item-edit d-none">
                <select class="form-select form-select-sm item-inventory-select" disabled>
                    ${inventoryOptionsHtml}
                </select>
            </div>
            ` : ''}
        </td>
        <td>
            <span class="qty-display">${item.quantity}</span>
            ${canEditOrderItem ? `
            <input type="number" class="qty-input edit-field d-none" value="${item.quantity}" min="1" disabled>
            ` : ''}
        </td>
        <td>
            <span class="bundle-total-display">${formatBundleTotal(item)}</span>
        </td>
        <td>
            <span class="price-display">$${item.unit_price.toFixed(2)}</span>
            ${canEditOrderItem ? `
            <input type="number" class="qty-input edit-field d-none" step="0.01" min="0" value="${item.unit_price.toFixed(2)}" disabled>
            ` : ''}
        </td>
        <td>
            <span class="subtotal-display">$${item.subtotal.toFixed(2)}</span>
        </td>
        <td>
            <div class="item-actions">
                ${canEditOrderItem ? `
                <button class="btn btn-sm btn-outline-secondary edit-item-btn" onclick="enterEditMode(${item.id})" title="Edit item">
                    <i class="bi bi-pencil"></i>
                </button>
                <button class="btn btn-sm btn-success d-none save-item-btn" onclick="saveItemEdit(${item.id})" title="Save changes">
                    <i class="bi bi-save"></i>
                </button>
                <button class="btn btn-sm btn-outline-secondary d-none cancel-item-btn" onclick="cancelItemEdit(${item.id})" title="Cancel">
                    <i class="bi bi-x-lg"></i>
                </button>
                ` : ''}
                ${canDeleteOrderItem ? `
                <button class="btn btn-sm btn-danger delete-item-btn" onclick="deleteItem(${item.id})" title="Remove item">
                    <i class="bi bi-trash"></i>
                </button>
                ` : ''}
            </div>
        </td>
    `;

    if (canEditOrderItem) {
        const select = row.querySelector('.item-inventory-select');
        if (select) {
            select.value = item.inventory.id;
        }
    }

    return row;
}

function enterEditMode(itemId) {
    const row = document.getElementById(`item-${itemId}`);
    if (!row) return;

    const qtyDisplay = row.querySelector('.qty-display');
    const priceDisplay = row.querySelector('.price-display');
    const qtyInput = row.querySelector('.qty-input.edit-field');
    const priceInput = row.querySelectorAll('.qty-input.edit-field')[1];
    const itemDisplay = row.querySelector('.item-display');
    const itemEdit = row.querySelector('.item-edit');
    const select = row.querySelector('.item-inventory-select');

    row.dataset.origInventoryId = select ? select.value : row.dataset.inventoryId;
    row.dataset.origQuantity = qtyInput ? qtyInput.value : qtyDisplay.textContent;
    row.dataset.origPrice = priceInput ? priceInput.value : priceDisplay.textContent.replace('$', '');

    if (itemDisplay) itemDisplay.classList.add('d-none');
    if (itemEdit) itemEdit.classList.remove('d-none');
    if (qtyDisplay) qtyDisplay.classList.add('d-none');
    if (priceDisplay) priceDisplay.classList.add('d-none');
    if (qtyInput) {
        qtyInput.classList.remove('d-none');
        qtyInput.disabled = false;
    }
    if (priceInput) {
        priceInput.classList.remove('d-none');
        priceInput.disabled = false;
    }
    if (select) {
        select.disabled = false;
    }

    toggleRowButtons(row, true);
}

function cancelItemEdit(itemId) {
    const row = document.getElementById(`item-${itemId}`);
    if (!row) return;

    const qtyDisplay = row.querySelector('.qty-display');
    const priceDisplay = row.querySelector('.price-display');
    const qtyInput = row.querySelector('.qty-input.edit-field');
    const priceInput = row.querySelectorAll('.qty-input.edit-field')[1];
    const itemDisplay = row.querySelector('.item-display');
    const itemEdit = row.querySelector('.item-edit');
    const select = row.querySelector('.item-inventory-select');

    if (select && row.dataset.origInventoryId) {
        select.value = row.dataset.origInventoryId;
    }
    if (qtyInput && row.dataset.origQuantity) {
        qtyInput.value = row.dataset.origQuantity;
        qtyDisplay.textContent = row.dataset.origQuantity;
    }
    if (priceInput && row.dataset.origPrice) {
        priceInput.value = row.dataset.origPrice;
        priceDisplay.textContent = `$${parseFloat(row.dataset.origPrice).toFixed(2)}`;
    }

    if (itemDisplay) itemDisplay.classList.remove('d-none');
    if (itemEdit) itemEdit.classList.add('d-none');
    if (qtyDisplay) qtyDisplay.classList.remove('d-none');
    if (priceDisplay) priceDisplay.classList.remove('d-none');
    if (qtyInput) {
        qtyInput.classList.add('d-none');
        qtyInput.disabled = true;
    }
    if (priceInput) {
        priceInput.classList.add('d-none');
        priceInput.disabled = true;
    }
    if (select) {
        select.disabled = true;
    }

    toggleRowButtons(row, false);
}

function saveItemEdit(itemId) {
    const row = document.getElementById(`item-${itemId}`);
    if (!row) return;

    const qtyInput = row.querySelector('.qty-input.edit-field');
    const priceInput = row.querySelectorAll('.qty-input.edit-field')[1];
    const select = row.querySelector('.item-inventory-select');

    const quantity = qtyInput ? parseInt(qtyInput.value, 10) : null;
    const unitPrice = priceInput ? parseFloat(priceInput.value) : null;
    const inventoryId = select ? parseInt(select.value, 10) : null;

    if (!inventoryId || !quantity || quantity <= 0 || unitPrice === null || unitPrice < 0) {
        alert('Please enter a valid item, quantity, and price.');
        return;
    }

    updateItem(itemId, {
        inventory_id: inventoryId,
        quantity: quantity,
        unit_price: unitPrice
    });
}

function toggleRowButtons(row, isEditing) {
    const editBtn = row.querySelector('.edit-item-btn');
    const saveBtn = row.querySelector('.save-item-btn');
    const cancelBtn = row.querySelector('.cancel-item-btn');
    const deleteBtn = row.querySelector('.delete-item-btn');

    if (editBtn) editBtn.classList.toggle('d-none', isEditing);
    if (deleteBtn) deleteBtn.classList.toggle('d-none', isEditing);
    if (saveBtn) saveBtn.classList.toggle('d-none', !isEditing);
    if (cancelBtn) cancelBtn.classList.toggle('d-none', !isEditing);
}

function deleteItem(itemId) {
    if (!confirm('Are you sure you want to remove this item?')) {
        return;
    }

    fetch(`/orders/${orderId}/item/${itemId}/delete/`, {
        method: 'POST',
        headers: {
            'X-CSRFToken': csrfToken
        }
    })
        .then(response => response.json())
        .then(data => {
            if (data.ok) {
                // Remove row from table
                const row = document.getElementById(`item-${itemId}`);
                row.remove();

                // Update order total
                updateOrderTotal(data.data.order_total);
            } else {
                alert(`Error: ${data.error}`);
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('An error occurred while deleting the item');
        });
}

function updateStatus() {
    const statusId = document.getElementById('status-select').value;

    if (!statusId) {
        alert('Please select a status');
        return;
    }

    fetch(`/orders/${orderId}/status/update/`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': csrfToken
        },
        body: JSON.stringify({ status_id: parseInt(statusId) })
    })
        .then(response => response.json())
        .then(data => {
            if (data.ok) {
                location.reload();
            } else {
                alert(`Error: ${data.error}`);
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('An error occurred while updating the status');
        });
}

function updateNote() {
    const noteInput = document.getElementById('order-note-input');
    const note = noteInput.value;

    fetch(`/orders/${orderId}/note/update/`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': csrfToken
        },
        body: JSON.stringify({ note: note })
    })
        .then(response => response.json())
        .then(data => {
            if (data.ok) {
                alert('Note updated successfully');
            } else {
                alert(`Error: ${data.error}`);
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('An error occurred while updating the note');
        });
}

function deleteOrder(orderId) {
    if (!confirm('Are you sure you want to delete this order?')) {
        return;
    }

    fetch(`/orders/${orderId}/delete/`, {
        method: 'POST',
        headers: {
            'X-CSRFToken': csrfToken
        }
    })
        .then(response => response.json())
        .then(data => {
            if (data.ok) {
                window.location.href = '/orders/';
            } else {
                alert(`Error: ${data.error}`);
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('An error occurred while deleting the order');
        });
}

/**
 * Helper function to update all order total displays
 */
function updateOrderTotal(total) {
    const formattedTotal = `$${total.toFixed(2)}`;
    const orderTotalEl = document.getElementById('order-total');
    const orderTotalFooterEl = document.getElementById('order-total-footer');

    if (orderTotalEl) {
        orderTotalEl.textContent = formattedTotal;
    }
    if (orderTotalFooterEl) {
        orderTotalFooterEl.textContent = formattedTotal;
    }
}

/**
 * Initialize form on page load
 */
document.addEventListener('DOMContentLoaded', function () {
    // Set initial state of add item form
    validateAddItemForm();

    // Allow Enter key to submit the add item form
    const addItemRow = document.getElementById('add-item-row');
    if (addItemRow) {
        addItemRow.addEventListener('keypress', function (e) {
            if (e.key === 'Enter') {
                e.preventDefault();
                const submitBtn = document.getElementById('add-item-submit');
                if (!submitBtn.disabled) {
                    submitInlineAddItem();
                }
            }
        });
    }
});
