# chatbot-RAG
This is a replication of Oakbridge app we developed in our organization, the exact functionality was modified but the core aspects remained the same.

This application has two roles viz Admin, User.

Admin functionality :
=> Admin logs in and upload pdf's for standard and a subject.
=> In the backend embeddings are generated to that file and stored in db.


Student Functionality :
=> Student standard is taken from jwt and based on the selected subject, he can ask queries to the chatbot in text/voice format and can get answer in both text and voice formats.
=> Chat history to get the entire chat history of the user is also supported.

Technologies :
-- RBAC
-- FastAPI
-- STT - TTS
-- Postgres Vector
-- Gemini API


## Application Screenshots

### 1. Login Page

![Login Page](screenshots/login.png)

### 2. Admin Pages

Admin can upload PDF documents for a particular standard and subject.

![Admin Landing](screenshots/admin_landing.png)
![File Upload - Embeddings Generation Success] (screenshots/fileupload_success.png)

### 3. Student Pages

Students can interact with the chatbot using text and voice, and access their chat history.

![Student Dashboard](screenshots/student_question_text.png)
![Student Dashboard](screenshots/student_question_voice.png)
