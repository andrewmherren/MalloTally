function getCsrfToken() {
    const name = "csrftoken";
    const cookies = document.cookie.split(";");
    for (let i = 0; i < cookies.length; i += 1) {
        const cookie = cookies[i].trim();
        if (cookie.startsWith(name + "=")) {
            return decodeURIComponent(cookie.substring(name.length + 1));
        }
    }
    return "";
}

function setEditMode(container, isEditing) {
    container.classList.toggle("edit-mode", isEditing);
}

function storeOriginalValues(container) {
    container.querySelectorAll(".edit-input").forEach((input) => {
        input.dataset.originalValue = input.value;
    });
}

function restoreOriginalValues(container) {
    container.querySelectorAll(".edit-input").forEach((input) => {
        if (input.dataset.originalValue !== undefined) {
            input.value = input.dataset.originalValue;
        }
    });
}

function updateDisplayFromInputs(container) {
    const displayBlock = container.querySelector(".display-block");
    const inputs = container.querySelectorAll(".edit-input");
    const values = {};
    inputs.forEach((input) => {
        values[input.name] = input.value;
    });

    if (values.name) {
        const nameEl = container.querySelector(".display-value");
        if (nameEl) {
            nameEl.textContent = values.name;
        }
        const titleTarget = container.dataset.titleTarget;
        if (titleTarget) {
            const titleEl = document.getElementById(titleTarget);
            if (titleEl) {
                titleEl.textContent = values.name;
            }
        }
    }

    if (displayBlock) {
        const isAddress = "street_address_1" in values || "city" in values || "state" in values;
        const isContact = "first_name" in values || "last_name" in values || "phone" in values;

        if (isAddress) {
            const lines = displayBlock.querySelectorAll("p");
            if (lines.length >= 2) {
                const line1 = values.street_address_1 || "";
                const line2 = values.street_address_2 || "";
                lines[0].innerHTML = line2 ? `${line1}<br>${line2}` : line1;
                const city = values.city || "";
                const state = values.state || "";
                const zip = values.zip_code || "";
                lines[1].textContent = `${city}, ${state} ${zip}`.trim();
            }
        }

        if (isContact) {
            const strong = displayBlock.querySelector("strong");
            if (strong) {
                const first = values.first_name || "";
                const last = values.last_name || "";
                strong.textContent = `${first} ${last}`.trim();
            }
            const title = displayBlock.querySelector(".contact-title");
            if (title) {
                if (values.title) {
                    title.textContent = values.title;
                } else {
                    title.remove();
                }
            }
            const phoneSpan = displayBlock.querySelector(".contact-phone");
            if (phoneSpan) {
                if (values.phone) {
                    const formattedPhone = formatPhone(values.phone);
                    phoneSpan.textContent = formattedPhone;
                } else {
                    phoneSpan.remove();
                }
            }
        }
    }
}

function formatPhone(value) {
    const digits = value.replace(/\D/g, "");
    if (digits.length === 10) {
        return `(${digits.slice(0, 3)}) ${digits.slice(3, 6)}-${digits.slice(6)}`;
    }
    return value;
}

function validatePhone(container, phoneValue) {
    const digits = phoneValue.replace(/\D/g, "");
    if (digits.length !== 10) {
        showErrors(container, { phone: ["Phone number must be exactly 10 digits."] });
        return null;
    }
    return digits;
}

async function postForm(url, data) {
    const response = await fetch(url, {
        method: "POST",
        headers: {
            "X-CSRFToken": getCsrfToken(),
            "X-Requested-With": "XMLHttpRequest",
            "Content-Type": "application/x-www-form-urlencoded",
        },
        body: new URLSearchParams(data),
    });

    const payload = await response.json();
    if (!response.ok) {
        throw payload;
    }
    return payload;
}

function showErrors(container, errors) {
    const errorBox = container.querySelector(".inline-errors");
    if (!errorBox) {
        return;
    }
    errorBox.innerHTML = "";
    Object.keys(errors).forEach((field) => {
        const messages = errors[field];
        const item = document.createElement("div");
        item.textContent = `${field}: ${messages.join(", ")}`;
        errorBox.appendChild(item);
    });
    errorBox.classList.add("visible");
}

function clearErrors(container) {
    const errorBox = container.querySelector(".inline-errors");
    if (errorBox) {
        errorBox.innerHTML = "";
        errorBox.classList.remove("visible");
    }
}

function gatherInputs(container) {
    const data = {};
    container.querySelectorAll(".edit-input").forEach((input) => {
        if (input.name) {
            data[input.name] = input.value.trim();
        }
    });
    return data;
}

function initEditableCards() {
    document.querySelectorAll(".editable-card, .editable-header").forEach((container) => {
        const editBtn = container.querySelector(".edit-toggle");
        const saveBtn = container.querySelector(".save-action");
        const cancelBtn = container.querySelector(".cancel-action");
        const deleteBtn = container.querySelector(".delete-action");
        const updateUrl = container.dataset.updateUrl || container.querySelector(".edit-input")?.dataset.updateUrl;

        if (editBtn) {
            editBtn.addEventListener("click", () => {
                clearErrors(container);
                storeOriginalValues(container);
                setEditMode(container, true);
            });
        }

        if (cancelBtn) {
            cancelBtn.addEventListener("click", () => {
                restoreOriginalValues(container);
                clearErrors(container);
                setEditMode(container, false);
            });
        }

        if (saveBtn && updateUrl) {
            saveBtn.addEventListener("click", async () => {
                clearErrors(container);
                const data = gatherInputs(container);
                if (data.phone) {
                    const digits = validatePhone(container, data.phone);
                    if (!digits) {
                        return;
                    }
                    data.phone = formatPhone(digits);
                }
                try {
                    await postForm(updateUrl, data);
                    if (data.phone) {
                        const phoneInput = container.querySelector(".edit-input[name='phone']");
                        if (phoneInput) {
                            phoneInput.value = data.phone;
                        }
                    }
                    updateDisplayFromInputs(container);
                    setEditMode(container, false);
                } catch (err) {
                    showErrors(container, err.errors || { error: ["Unable to save changes."] });
                }
            });
        }

        if (deleteBtn) {
            deleteBtn.addEventListener("click", async () => {
                const deleteUrl = container.dataset.deleteUrl || deleteBtn.dataset.deleteUrl;
                if (!deleteUrl) {
                    return;
                }
                const redirectUrl = deleteBtn.dataset.redirectUrl;
                openConfirmModal("Are you sure you want to delete this item?", async () => {
                    try {
                        await postForm(deleteUrl, {});
                        if (redirectUrl) {
                            window.location.href = redirectUrl;
                            return;
                        }
                        window.location.reload();
                    } catch (err) {
                        showErrors(container, err.errors || { error: ["Unable to delete."] });
                    }
                });
            });
        }
    });
}

function initAddForms() {
    document.querySelectorAll(".add-toggle").forEach((btn) => {
        btn.addEventListener("click", () => {
            const target = document.querySelector(btn.dataset.target);
            if (target) {
                target.classList.toggle("show");
            }
        });
    });

    document.querySelectorAll(".add-form").forEach((form) => {
        const saveBtn = form.querySelector(".save-create");
        const cancelBtn = form.querySelector(".cancel-create");

        if (cancelBtn) {
            cancelBtn.addEventListener("click", () => {
                form.querySelectorAll(".edit-input").forEach((input) => {
                    input.value = "";
                });
                form.classList.remove("show");
                clearErrors(form);
            });
        }

        if (saveBtn) {
            saveBtn.addEventListener("click", async () => {
                clearErrors(form);
                const data = gatherInputs(form);
                if (data.phone) {
                    const digits = validatePhone(form, data.phone);
                    if (!digits) {
                        return;
                    }
                    data.phone = formatPhone(digits);
                }
                const url = form.dataset.createUrl;
                try {
                    await postForm(url, data);
                    window.location.reload();
                } catch (err) {
                    showErrors(form, err.errors || { error: ["Unable to create."] });
                }
            });
        }
    });
}

document.addEventListener("DOMContentLoaded", () => {
    initModal();
    formatInitialPhoneNumbers();
    initEditableCards();
    initAddForms();
    initCustomerDelete();
});

function formatInitialPhoneNumbers() {
    document.querySelectorAll(".contact-phone").forEach((phoneSpan) => {
        const phoneText = phoneSpan.textContent.trim();
        if (phoneText) {
            phoneSpan.textContent = formatPhone(phoneText);
        }
    });
}

function initCustomerDelete() {
    document.addEventListener("click", (event) => {
        const button = event.target.closest(".header-actions .delete-action");
        if (!button) {
            return;
        }
        event.preventDefault();
        const deleteUrl = button.dataset.deleteUrl;
        const redirectUrl = button.dataset.redirectUrl;
        if (!deleteUrl) {
            return;
        }
        openConfirmModal("Are you sure you want to delete this customer?", async () => {
            await postForm(deleteUrl, {});
            if (redirectUrl) {
                window.location.href = redirectUrl;
            }
        });
    });
}

let modalState = { onConfirm: null };

function initModal() {
    const overlay = document.getElementById("confirm-modal");
    if (!overlay) {
        return;
    }
    const cancelBtn = overlay.querySelector(".modal-cancel");
    const confirmBtn = overlay.querySelector(".modal-confirm");

    cancelBtn.addEventListener("click", closeConfirmModal);
    overlay.addEventListener("click", (event) => {
        if (event.target === overlay) {
            closeConfirmModal();
        }
    });

    confirmBtn.addEventListener("click", async () => {
        if (typeof modalState.onConfirm === "function") {
            await modalState.onConfirm();
        }
        closeConfirmModal();
    });
}

function openConfirmModal(message, onConfirm) {
    const overlay = document.getElementById("confirm-modal");
    if (!overlay) {
        return;
    }
    const messageEl = overlay.querySelector(".modal-message");
    messageEl.textContent = message;
    overlay.setAttribute("aria-hidden", "false");
    overlay.classList.add("show");
    modalState.onConfirm = onConfirm;
}

function closeConfirmModal() {
    const overlay = document.getElementById("confirm-modal");
    if (!overlay) {
        return;
    }
    overlay.setAttribute("aria-hidden", "true");
    overlay.classList.remove("show");
    modalState.onConfirm = null;
}
