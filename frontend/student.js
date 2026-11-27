
const API_BASE_URL = "http://127.0.0.1:8000";

let accessToken = sessionStorage.getItem("accessToken");
let contextId = null;

let mediaRecorder = null;
let audioChunks = [];
let audioStream = null;

// Temporary values until student-specific selection is implemented.
const standardId = 1;
const subjectId = 1;

// DOM elements
const chatContainer = document.getElementById("chatContainer");
const questionInput = document.getElementById("questionInput");
const statusElement = document.getElementById("status");
const sendBtn = document.getElementById("sendBtn");
const newChatBtn = document.getElementById("newChatBtn");
const logoutBtn = document.getElementById("logoutBtn");

const recordBtn = document.getElementById("recordBtn");
const stopBtn = document.getElementById("stopBtn");
const voiceStatus = document.getElementById("voiceStatus");
const audioPlayer = document.getElementById("audioPlayer");

const historyBtn = document.getElementById("historyBtn");
const historySidebar = document.getElementById("historySidebar");
const chatHistory = document.getElementById("chatHistory");

// Check login
if (!accessToken) {
    window.location.replace("/");
}

// Authorization headers
function getAuthHeaders() {
    return {
        "Authorization": `Bearer ${accessToken}`
    };
}

// Display chat messages
function addMessage(message, sender) {

    const messageElement = document.createElement("div");

    messageElement.className = `message ${sender}`;
    messageElement.textContent = message;

    chatContainer.appendChild(messageElement);

    chatContainer.scrollTop = chatContainer.scrollHeight;
}

// Send text question
async function sendQuestion() {

    const question = questionInput.value.trim();

    if (!question) {
        return;
    }

    if (!accessToken) {
        logout();
        return;
    }

    addMessage(question, "user");

    questionInput.value = "";

    sendBtn.disabled = true;
    statusElement.textContent = "Thinking...";

    try {

        const response = await fetch(
            `${API_BASE_URL}/student/ask`,
            {
                method: "POST",
                headers: {
                    ...getAuthHeaders(),
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    context_id: contextId,
                    standard_id: standardId,
                    subject_id: subjectId,
                    question: question
                })
            }
        );

        const data = await response.json();

        if (response.status === 401) {
            logout();
            return;
        }

        if (!response.ok) {
            throw new Error(data.detail || "Unable to get answer");
        }

        contextId = data.context_id;

        addMessage(data.answer, "assistant");

        statusElement.textContent = "Ready";

    } catch (error) {

        console.error(error);

        addMessage(error.message, "assistant");

        statusElement.textContent = "Request failed";

    } finally {

        sendBtn.disabled = false;
        questionInput.focus();

    }
}

// Start voice recording
async function startRecording() {

    console.log("Start Recording clicked");

    try {

        if (!navigator.mediaDevices ||
            !navigator.mediaDevices.getUserMedia) {

            throw new Error(
                "Microphone access is unavailable. Use localhost or HTTPS."
            );
        }

        audioStream = await navigator.mediaDevices.getUserMedia({
            audio: true
        });

        audioChunks = [];

        let mimeType = "";

        if (MediaRecorder.isTypeSupported("audio/webm;codecs=opus")) {
            mimeType = "audio/webm;codecs=opus";
        } else if (MediaRecorder.isTypeSupported("audio/mp4")) {
            mimeType = "audio/mp4";
        }

        mediaRecorder = new MediaRecorder(
            audioStream,
            mimeType ? { mimeType } : {}
        );

        mediaRecorder.ondataavailable = function(event) {

            if (event.data.size > 0) {
                audioChunks.push(event.data);
            }

        };

        mediaRecorder.onstop = function() {

            // Release microphone after final data is available
            if (audioStream) {
                audioStream.getTracks().forEach(track => track.stop());
                audioStream = null;
            }

            sendVoiceQuestion();

        };

        mediaRecorder.onerror = function(event) {

            console.error("Recorder error:", event.error);

            voiceStatus.textContent = "Recording failed.";

        };

        mediaRecorder.start();

        recordBtn.disabled = true;
        stopBtn.disabled = false;

        voiceStatus.textContent = "Recording...";

        console.log("Recording started:", mediaRecorder.mimeType);

    } catch (error) {

        console.error("Microphone error:", error);

        voiceStatus.textContent = error.message;

        if (audioStream) {
            audioStream.getTracks().forEach(track => track.stop());
            audioStream = null;
        }

    }
}

// Stop voice recording
function stopRecording() {

    console.log("Stop button clicked");

    if (!mediaRecorder || mediaRecorder.state !== "recording") {

        console.log("Recorder is not recording");

        return;
    }

    // Stop recording
    mediaRecorder.stop();

    recordBtn.disabled = false;
    stopBtn.disabled = true;

    voiceStatus.textContent = "Processing your voice...";

}

// Upload voice and receive spoken answer
async function sendVoiceQuestion() {

    const mimeType = mediaRecorder.mimeType;

    const audioBlob = new Blob(audioChunks, {
        type: mimeType
    });

    if (audioBlob.size === 0) {

        voiceStatus.textContent = "No audio recorded.";

        return;
    }

    const formData = new FormData();

    let extension = ".webm";

    if (mimeType.includes("mp4")) {
        extension = ".m4a";
    } else if (mimeType.includes("ogg")) {
        extension = ".ogg";
    }

    formData.append(
        "audio",
        audioBlob,
        `recording${extension}`
    );

    formData.append("standard_id", standardId);
    formData.append("subject_id", subjectId);

    if (contextId !== null) {
        formData.append("context_id", contextId);
    }

    try {

        voiceStatus.textContent = "Uploading voice...";

        const response = await fetch(
            `${API_BASE_URL}/student/ask-by-voice`,
            {
                method: "POST",
                headers: getAuthHeaders(),
                body: formData
            }
        );

        if (response.status === 401) {
            logout();
            return;
        }

        if (!response.ok) {

            let errorMessage = "Voice request failed";

            try {
                const errorData = await response.json();
                errorMessage = errorData.detail || errorMessage;
            } catch {
                // Keep default error message
            }

            throw new Error(errorMessage);
        }

        // Update conversation ID
        const returnedContextId =
            response.headers.get("X-Context-ID");

        if (returnedContextId) {
            contextId = Number(returnedContextId);
        }

        // Display recognized question
        const recognizedQuestion =
            response.headers.get("X-Recognized-Question");

        if (recognizedQuestion) {
            addMessage(recognizedQuestion, "user");
        }

        // Receive generated audio
        const responseBlob = await response.blob();

        const audioUrl = URL.createObjectURL(responseBlob);

        audioPlayer.src = audioUrl;
        audioPlayer.hidden = false;

        await audioPlayer.play();

        voiceStatus.textContent = "Voice response ready";

    } catch (error) {

        console.error("Voice request error:", error);

        voiceStatus.textContent = error.message;

    }

}

// Start a new conversation
function startNewChat() {

    contextId = null;

    chatContainer.innerHTML = "";

    addMessage(
        "Hello! Ask me a question using text or voice.",
        "assistant"
    );

    audioPlayer.pause();
    audioPlayer.removeAttribute("src");
    audioPlayer.hidden = true;

    statusElement.textContent = "New conversation started";
    voiceStatus.textContent = "Voice input is ready.";

}

// Load chat history
async function loadChatHistory() {

    chatHistory.innerHTML = "<p>Loading chat history...</p>";

    try {

        const response = await fetch(
            `${API_BASE_URL}/student/chat-history`,
            {
                method: "GET",
                headers: getAuthHeaders()
            }
        );

        if (response.status === 401) {
            logout();
            return;
        }

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Unable to load chat history");
        }

        chatHistory.innerHTML = "";

        if (data.length === 0) {

            chatHistory.innerHTML = "<p>No previous conversations.</p>";

            return;
        }

        data.forEach(chat => {

            const chatItem = document.createElement("button");

            chatItem.className = "history-item";

            chatItem.textContent =
                `Conversation ${chat.context_id}`;

            chatItem.addEventListener("click", function() {

                loadConversation(chat);

            });

            chatHistory.appendChild(chatItem);

        });

    } catch (error) {

        console.error(error);

        chatHistory.innerHTML =
            `<p>${error.message}</p>`;

    }

}

// Load selected conversation
async function loadConversation(chat) {

    /*
       This function assumes the chat-history endpoint returns
       context_id and messages for each conversation.

       If your response schema differs, we will adjust this
       function to match it.
    */

    contextId = chat.context_id;

    chatContainer.innerHTML = "";

    if (chat.messages && chat.messages.length > 0) {

        chat.messages.forEach(message => {

            addMessage(message.content, message.role);

        });

    } else {

        addMessage(
            "Conversation selected. Message loading needs the history response format.",
            "assistant"
        );

    }

    statusElement.textContent =
        `Conversation ${contextId} loaded`;

}

// Logout
function logout() {

    if (audioStream) {
        audioStream.getTracks().forEach(track => track.stop());
        audioStream = null;
    }

    if (mediaRecorder && mediaRecorder.state === "recording") {
        mediaRecorder.stop();
    }

    if (audioPlayer) {
        audioPlayer.pause();
    }

    sessionStorage.removeItem("accessToken");

    accessToken = null;
    contextId = null;

    window.location.replace("/");

}

// Event listeners
sendBtn.addEventListener("click", sendQuestion);

questionInput.addEventListener("keydown", function(event) {

    if (event.key === "Enter") {
        sendQuestion();
    }

});

newChatBtn.addEventListener("click", startNewChat);

logoutBtn.addEventListener("click", logout);

recordBtn.addEventListener("click", startRecording);

stopBtn.addEventListener("click", stopRecording);

historyBtn.addEventListener("click", function() {

    historySidebar.classList.toggle("hidden");

    if (!historySidebar.classList.contains("hidden")) {
        loadChatHistory();
    }

});
