from fastapi import APIRouter, Depends, HTTPException, UploadFile, File as FastAPIFile, Form
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.schemas.auth import AskQuestion, ChatHistoryResponse, SpeechToTextResponse,TextToSpeechRequest
from app.models.chat_session import ChatSession
from app.models.chat_message import ChatMessage
from app.core.dependencies import get_current_token_payload
from app.core.dependencies import require_role
from sqlalchemy import select
import os
import tempfile
from fastapi.responses import StreamingResponse
from io import BytesIO
from app.core.speech import generate_speech, transcribe_audio
from app.core.question_answering import answer_question
import base64



from fastapi import UploadFile, File as FastAPIFile, HTTPException
from app.core.speech import transcribe_audio

student_router = APIRouter(prefix="/student", tags=['Student'], dependencies = [Depends(require_role(1))])


@student_router.post("/ask")
def ask_question(
    request: AskQuestion,
    db: Session = Depends(get_db),
    payload: dict = Depends(get_current_token_payload)
):
    return answer_question(
        db=db,
        user_id=int(payload["sub"]),
        standard_id=request.standard_id,
        subject_id=request.subject_id,
        question=request.question,
        context_id=request.context_id
    )

# 1 take userid from jwt
# 2 from chat_session get all context_id's for that user
# 3 goto chat_message for all the above context_ids get the records.. groupby contextids..


@student_router.get("/chat-history", response_model=list[ChatHistoryResponse])
def get_student_chat_history(db: Session = Depends(get_db), payload: dict = Depends(get_current_token_payload)) :
    
    stmt = (select(ChatMessage.context_id, 
                      ChatMessage.content,
                      ChatMessage.role,
                      ChatMessage.created_at)
                      .join(ChatSession, ChatMessage.context_id == ChatSession.context_id)
                      .where(ChatSession.user_id == int(payload["sub"]))
                      .order_by(ChatMessage.context_id, ChatMessage.created_at)
                )
    res = db.execute(stmt).all()
    chat_history = {}

    for message in res :
        if message.context_id not in chat_history :
            chat_history[message.context_id] = {
                "context_id": message.context_id,
                "messages": []
            }
        chat_history[message.context_id]["messages"].append(
            {
             "role": message.role,
             "content": message.content,
             "created_at": message.created_at
            }
        )
    return(chat_history.values())       


@student_router.post("/ask-by-voice", response_model=SpeechToTextResponse)
def ask_by_voice(audio: UploadFile = FastAPIFile(...), standard_id: int = Form(...), subject_id: int = Form(...), 
                 context_id: int | None = Form(None), db: Session =Depends(get_db), payload: dict = Depends(get_current_token_payload)) :
    
    allowed_extensions = { ".m4a", ".webm"}

    extension = os.path.splitext(audio.filename or "")[1].lower()

    if extension not in allowed_extensions :
        raise HTTPException(status_code=400, detail="Unsupported audio format")
    
    temp_path = None
    try :
        with tempfile.NamedTemporaryFile(delete=False, suffix=extension) as temp_file:
            temp_path = temp_file.name
            file_size = 0
            
            while chunk := audio.file.read(1024 * 1024) :
                file_size += len(chunk)

                if file_size > 20 * 1024 * 1024:
                   raise HTTPException(status_code=413, detail="Audio file cannot exceed 20MB")
                temp_file.write(chunk)
        if file_size == 0 :
            raise HTTPException(status_code=400, detail="Audio file is empty")  

        question = transcribe_audio(temp_path)
        if not question.strip() :
            raise HTTPException(status_code=400, detail="Could not recognize speech")
        
        result = answer_question(db=db, user_id = int(payload["sub"]),
                                standard_id=standard_id, subject_id=subject_id, question=question, context_id=context_id)
        
        audio_data = generate_speech(result["answer"])
        with open("speech.wav", "wb") as audio_file:
            audio_file.write(audio_data)

        audio_base64 = base64.b64encode(audio_data).decode("utf-8")
        # return {
        #     **result,
        #     "audio": audio_base64,
        #     "audio_mime_type": "audio/wav"
        # }
        return StreamingResponse(
                BytesIO(audio_data),
                media_type="audio/wav"
            )
    
    finally:
        if temp_path and os.path.exists(temp_path) :
            os.remove(temp_path)
        audio.file.close()    


@student_router.post("/text-to-speech")
def text_to_speech(request: TextToSpeechRequest, payload: dict = Depends(get_current_token_payload)) :
    audio_data = generate_speech(request.text)
    with open("speech.wav", "wb") as audio_file:
        audio_file.write(audio_data)

    return StreamingResponse(BytesIO(audio_data), 
                             media_type="audio/wav",
                             headers={"Content-Disposition": "inline; filename=speech.wav"})