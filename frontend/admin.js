
const API_BASE_URL = "http://127.0.0.1:8000";

let accessToken = sessionStorage.getItem("accessToken");

// DOM elements
const uploadForm = document.getElementById("uploadForm");
const uploadBtn = document.getElementById("uploadBtn");
const uploadStatus = document.getElementById("uploadStatus");
const logoutBtn = document.getElementById("logoutBtn");

// Check login
if (!accessToken) {
    window.location.href = "/";
}

// Upload PDF
uploadForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const standardId = document.getElementById("standardId").value;
    const subjectId = document.getElementById("subjectId").value;
    const pdfFile = document.getElementById("pdfFile").files[0];

    if (!pdfFile) {
        uploadStatus.textContent = "Please select a PDF file";
        return;
    }

    const formData = new FormData();

    formData.append("standard_id", standardId);
    formData.append("subject_id", subjectId);
    formData.append("uploaded_file", pdfFile);

    uploadBtn.disabled = true;
    uploadBtn.textContent = "Uploading...";
    uploadStatus.textContent = "";

    try {

        const response = await fetch(
            `${API_BASE_URL}/admin/files/upload-files`,
            {
                method: "POST",
                headers: {
                    "Authorization": `Bearer ${accessToken}`
                },
                body: formData
            }
        );

        const data = await response.json();

        if (response.status === 401) {
            logout();
            return;
        }

        if (!response.ok) {
            throw new Error(data.detail || "PDF upload failed");
        }

        uploadStatus.textContent =
            `${data.message}. File ID: ${data.file_id}`;

        uploadForm.reset();

    } catch (error) {

        console.error(error);

        uploadStatus.textContent = error.message;

    } finally {

        uploadBtn.disabled = false;
        uploadBtn.textContent = "Upload PDF";

    }

});

// Logout
function logout() {

    sessionStorage.removeItem("accessToken");

    accessToken = null;

    window.location.replace("/");

}

logoutBtn.addEventListener("click", logout);
