from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException, status
from app.core.dependencies import require_role
import uuid
from pathlib import Path
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.file import File as FileModel
from app.models.subject import Subject
from pypdf import PdfReader
from app.core.chunking import chunk_text
from app.core.embeddings import generate_embeddings
from app.models.file_embedding import FileEmbedding


admin_files_router = APIRouter(prefix="/admin/files", tags=["Admin - Files"], dependencies=[Depends(require_role(0))])

UPLOAD_DIR = Path("uploads")

@admin_files_router.post("/upload-files")
async def upload_file(standard_id:int = Form(...), subject_id: int = Form(...), uploaded_file: UploadFile = File(...), db:Session= Depends(get_db)):
    subject = db.get(Subject, subject_id)
    if not subject :
        raise HTTPException(status_code=404, detail="Subject not found")
    
    if subject.standard_id != standard_id :
        raise HTTPException(status_code=404, detail="Subject not belong to stnadard")

    if not uploaded_file.filename.lower().endswith(".pdf") :
       return HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only PDF's are allowed")
    
    if uploaded_file.content_type != "application/pdf":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid file content")
    
    file_header = await uploaded_file.read(5)

    if file_header != b"%PDF-" :
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid PDF File")
    await uploaded_file.seek(0)

    unique_filename = f"{uuid.uuid4()}.pdf"

    file_directory = UPLOAD_DIR / str(standard_id) / str(subject_id)
    file_directory.mkdir(parents=True, exist_ok=True)

    file_path = file_directory / unique_filename

    with file_path.open("wb") as buffer :
        while chunk := await uploaded_file.read(1024 * 1024) :
            buffer.write(chunk)
    await uploaded_file.close()        
    

    # reader = PdfReader(str(file_path))
    # extracted_text = ""

    # for page_number, page in enumerate(reader.pages, start=1) :
    #     page_text = page.extract_text()

    #     if page_text:
    #         extracted_text += page_text + "\n"
    # new_file = FileModel(standard_id=standard_id, subject_id=subject_id, name=uploaded_file.filename, file_path=str(file_path))
    # try :
    #     db.add(new_file)
    #     db.commit()
    #     db.refresh(new_file)
    # except Exception :
    #     db.rollback()
    #     if file_path.exists():
    #         file_path.unlink()
    #         raise
    # sample_text = "A" * 2500
    # chunks = chunk_text(sample_text)

    # print("Total chunks: ", len(chunks))
    # for index, chunk in enumerate(chunks) :
    #     print(index, len(chunk))

    # chunks = ["Photosynthesis is the process by which plants make food.",
    # "Chlorophyll absorbs sunlight for photosynthesis.",
    # "Python is a programming language."]

    # embeddings = generate_embededings(chunks)
    # print("Totla embeddings:", len(embeddings))
    # print("Dimensions :", len(embeddings[0]))
    # print("First embedding:", embedding[0])

    # return {
    #         "message": "PDF uploaded successfully",
    #         "std_id": new_file.standard_id,
    #         "filename": new_file.name,
    #         "file_id": new_file.file_id,
    #         "subject_id" :new_file.subject_id,
    #         "extracted_characters": len(extracted_text)
    #         }

    try :
        # extract text from PDF
        reader = PdfReader(str(file_path))
        extracted_text = ""

        for page_number, page in enumerate(reader.pages, start=1) :
            page_text = page.extract_text()
            
            if page_text :
                extracted_text += page_text + "\n"
        if not extracted_text.strip() :
            raise HTTPException(status_code=400, detail="No extractable text found in PDF")

        # split text into chunks 
        chunks = chunk_text(extracted_text)

        if not chunks :
            raise HTTPException(status_code=400, detail="Unable to generate text chunks") 
        print("Total Chunks: ", len(chunks))

        # Generate embeddings
        embeddings = generate_embeddings(chunks)
        for i, embedding in enumerate(embeddings):
            print(f"Chunk {i} first 10 values:", embedding[:10])
        if len(chunks) != len(embeddings):
            raise HTTPException(
                status_code=500,
                detail="Mismatch between chunks and generated embeddings"
            )
        # create file metadata
        new_file = FileModel(standard_id=standard_id, subject_id=subject_id, 
                             name=uploaded_file.filename,file_path=str(file_path))      
        
        db.add(new_file)

        # generate file_id without committing the transaction
        db.flush()

        # create embedding records
        embedding_records = []

        for index, chunk in enumerate(chunks) :
            record = FileEmbedding(file_id=new_file.file_id, chunk_index=index,
                                   chunk_text=chunk, embedding=embeddings[index])
            
            embedding_records.append(record)

         # save all records
        db.add_all(embedding_records)
        db.commit()
        db.refresh(new_file)

    except Exception :
        db.rollback()

        if file_path.exists():
            file_path.unlink()
        raise

    return {
        "message": "PDF uploaded and embeddings generated successfully",
        "std_id": new_file.standard_id,
        "filename": new_file.name,
        "file_id": new_file.file_id,
        "subject_id": new_file.subject_id,
        "total_pages": len(reader.pages),
        "extracted_characters": len(extracted_text),
        "total_chunks": len(chunks),
        "total_embeddings": len(embeddings),
        "embedding_dimension": len(embeddings[0])
    }           

