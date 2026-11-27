
const API_BASE_URL = "http://127.0.0.1:8000";

let accessToken = null;

const loginForm = document.getElementById("loginForm");
const loginMessage = document.getElementById("loginMessage");
const loginBtn = document.getElementById("loginBtn");

// Decode JWT and retrieve user role
function getUserRole(token) {

    const payload = token.split(".")[1];

    const base64 = payload
        .replace(/-/g, "+")
        .replace(/_/g, "/");

    const decoded = atob(base64);

    const userData = JSON.parse(decoded);

    return Number(userData.role);
}

// Login
loginForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const username = document.getElementById("username").value.trim();
    const password = document.getElementById("password").value;

    loginMessage.textContent = "";

    loginBtn.disabled = true;
    loginBtn.textContent = "Logging in...";

    try {

        const formData = new URLSearchParams();

        formData.append("username", username);
        formData.append("password", password);

        const response = await fetch(
            `${API_BASE_URL}/auth/login`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/x-www-form-urlencoded"
                },
                body: formData
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Login failed");
        }

        accessToken = data.access_token;

        if (!accessToken) {
            throw new Error("Access token not received");
        }

        const role = getUserRole(accessToken);

        if (role !== 0 && role !== 1) {
            throw new Error("Invalid user role");
        }

        sessionStorage.setItem("accessToken", accessToken);

        loginForm.reset();

        if (role === 0) {
            window.location.href = "/static/admin.html";
        }
        else {
            window.location.href = "/static/student.html";
        }

    } catch (error) {

        loginMessage.textContent = error.message;
        loginMessage.className = "error";

    } finally {

        loginBtn.disabled = false;
        loginBtn.textContent = "Login";

    }

});
