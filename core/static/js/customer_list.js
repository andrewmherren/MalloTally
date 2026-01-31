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

function initAddCustomer() {
    const addToggle = document.querySelector(".add-customer-button");
    const form = document.getElementById("customer-add-form");
    if (!addToggle || !form) {
        return;
    }

    addToggle.addEventListener("click", () => {
        form.classList.toggle("show");
    });

    form.querySelector(".cancel-create").addEventListener("click", () => {
        form.classList.remove("show");
        form.querySelectorAll(".edit-input").forEach((input) => {
            input.value = "";
        });
        clearErrors(form);
    });

    form.querySelector(".save-create").addEventListener("click", async () => {
        clearErrors(form);
        const data = gatherInputs(form);
        const url = form.dataset.createUrl;
        const redirectTemplate = form.dataset.redirectTemplate;
        try {
            const payload = await postForm(url, data);
            if (payload.id && redirectTemplate) {
                window.location.href = redirectTemplate.replace("/0/", `/${payload.id}/`);
                return;
            }
            window.location.reload();
        } catch (err) {
            showErrors(form, err.errors || { error: ["Unable to create."] });
        }
    });
}

document.addEventListener("DOMContentLoaded", () => {
    initAddCustomer();
});
