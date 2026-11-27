
from sqlalchemy import select
from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.models.chat_session import ChatSession
from app.models.chat_message import ChatMessage
from app.models.standard import Standard
from app.models.subject import Subject

from app.core.embeddings import generate_embeddings
from app.core.retrieval import retrieve_chunks
from app.core.generation import generate_answer


def answer_question(
    db: Session,
    user_id: int,
    standard_id: int,
    subject_id: int,
    question: str,
    context_id: int | None = None
):
    is_existing_session = context_id is not None
    # 1. Validate or create chat session
    if context_id is not None:
        chat_session = db.get(ChatSession, context_id)

        if chat_session is None:
            raise HTTPException(status_code=404, detail="Chat session not found")

        if chat_session.user_id != user_id:
            raise HTTPException(status_code=403, detail="Context id is not your session")

        if (chat_session.standard_id != standard_id
                or chat_session.subject_id != subject_id):
            raise HTTPException(
                status_code=400,
                detail="Standard or subject does not match this chat session"
            )

        context_id = chat_session.context_id

    else:
        chat_session = ChatSession(
            user_id=user_id,
            standard_id=standard_id,
            subject_id=subject_id
        )
        db.add(chat_session)
        db.flush()
        context_id = chat_session.context_id

    # 2. Retrieve chat history
    history_text = ""

    if is_existing_session:
        statement = (
            select(ChatMessage)
            .where(ChatMessage.context_id == context_id)
            .order_by(ChatMessage.created_at.desc(), ChatMessage.id.desc())
            .limit(4)
        )

        messages = db.scalars(statement).all()
        messages.reverse()

        history_text = "\n".join(
            f"{'Student' if message.role == 'user' else 'Assistant'}: {message.content}"
            for message in messages
        )

    # 3. Validate standard and subject
    standard = db.get(Standard, standard_id)

    if not standard:
        raise HTTPException(status_code=400, detail="Standard not found")

    subject = db.get(Subject, subject_id)

    if not subject or subject.standard_id != standard_id:
        raise HTTPException(
            status_code=400,
            detail="Subject not found for this standard"
        )

    # 4. Generate question embedding
    embeddings = generate_embeddings([question])
    question_embedding = embeddings[0]

    # 5. Retrieve relevant chunks
    results = retrieve_chunks(
        db=db,
        standard_id=standard_id,
        subject_id=subject_id,
        question_embedding=question_embedding,
        top_k=3
    )

    # 6. Generate answer
    if not results:
        context = ""
        answer = "The requested information is not available in the provided study material."
    else:
        context = "\n\n".join(
            f"Source: {row.name}\n"
            f"Chunk {row.chunk_index}:\n{row.chunk_text}"
            for row in results
        )

        answer = generate_answer(
            context=context,
            question=question,
            history=history_text
        )

    # 7. Save conversation messages
    user_message = ChatMessage(
        context_id=context_id,
        role="user",
        content=question
    )

    assistant_message = ChatMessage(
        context_id=context_id,
        role="assistant",
        content=answer
    )

    db.add_all([user_message, assistant_message])
    db.commit()

    # 8. Return response
    return {
        "context_id": context_id,
        "question": question,
        "answer": answer,
        "sources": [
            {
                "file_id": row.file_id,
                "file_name": row.name,
                "chunk_index": row.chunk_index,
                "chunk_text": row.chunk_text,
                "distance": float(row.distance)
            }
            for row in results
        ]
    }
