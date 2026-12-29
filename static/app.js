const form = document.querySelector("#user-form");
const userId = document.querySelector("#user-id");
const firstname = document.querySelector("#firstname");
const lastname = document.querySelector("#lastname");
const email = document.querySelector("#email");
const password = document.querySelector("#password");
const passwordHelp = document.querySelector("#password-help");
const formTitle = document.querySelector("#form-title");
const saveButton = document.querySelector("#save-button");
const cancelButton = document.querySelector("#cancel-button");
const usersBody = document.querySelector("#users-body");
const message = document.querySelector("#message");

function showMessage(text, type) {
    message.textContent = text;
    message.className = type;
}

async function api(path, options = {}) {
    const response = await fetch(path, {
        headers: { "Content-Type": "application/json" },
        ...options,
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
        const detail = data.detail || `Request failed (${response.status}).`;
        throw new Error(typeof detail === "string" ? detail : "Request failed.");
    }
    return data;
}

async function loadUsers() {
    try {
        const users = await api("/api/users");
        usersBody.innerHTML = "";
        if (users.length === 0) {
            usersBody.innerHTML = '<tr><td colspan="5">No users yet.</td></tr>';
            return;
        }
        users.forEach((user) => {
            const row = document.createElement("tr");
            row.innerHTML = `
                <td>${user.id}</td>
                <td>${escapeHtml(user.firstname)}</td>
                <td>${escapeHtml(user.lastname)}</td>
                <td>${escapeHtml(user.email)}</td>
                <td><div class="row-actions">
                    <button type="button" data-action="edit" data-id="${user.id}">Edit</button>
                    <button type="button" class="danger" data-action="delete" data-id="${user.id}">Delete</button>
                </div></td>`;
            usersBody.appendChild(row);
        });
    } catch (error) {
        showMessage(error.message, "error");
    }
}

function escapeHtml(value) {
    const element = document.createElement("div");
    element.textContent = value;
    return element.innerHTML;
}

function resetForm() {
    form.reset();
    userId.value = "";
    formTitle.textContent = "Create user";
    saveButton.textContent = "Create user";
    cancelButton.hidden = true;
    password.required = true;
    passwordHelp.textContent = "Use at least 6 characters.";
}

form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const id = userId.value;
    const payload = {
        firstname: firstname.value.trim(),
        lastname: lastname.value.trim(),
        email: email.value.trim(),
    };
    if (password.value) {
        payload.password = password.value;
    }
    if (!id) {
        payload.password = password.value;
    }

    try {
        if (id) {
            await api(`/api/users/${id}`, {
                method: "PUT",
                body: JSON.stringify(payload),
            });
            showMessage("User updated.", "success");
        } else {
            await api("/api/users", {
                method: "POST",
                body: JSON.stringify(payload),
            });
            showMessage("User created.", "success");
        }
        resetForm();
        await loadUsers();
    } catch (error) {
        showMessage(error.message, "error");
    }
});

usersBody.addEventListener("click", async (event) => {
    const button = event.target.closest("button[data-action]");
    if (!button) return;
    const id = button.dataset.id;
    if (button.dataset.action === "delete") {
        if (!window.confirm("Delete this user?")) return;
        try {
            await api(`/api/users/${id}`, { method: "DELETE" });
            showMessage("User deleted.", "success");
            await loadUsers();
        } catch (error) {
            showMessage(error.message, "error");
        }
        return;
    }

    try {
        const user = await api(`/api/users/${id}`);
        userId.value = user.id;
        firstname.value = user.firstname;
        lastname.value = user.lastname;
        email.value = user.email;
        password.value = "";
        formTitle.textContent = "Edit user";
        saveButton.textContent = "Save changes";
        cancelButton.hidden = false;
        password.required = false;
        passwordHelp.textContent = "Leave blank to keep the current password.";
        document.querySelector("#create").scrollIntoView();
    } catch (error) {
        showMessage(error.message, "error");
    }
});

cancelButton.addEventListener("click", resetForm);
document.querySelector("#refresh-button").addEventListener("click", loadUsers);

resetForm();
loadUsers();

