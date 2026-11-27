from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.file import File
from app.models.file_embedding import FileEmbedding

def retrieve_chunks(db: Session, standard_id: int, subject_id: int,
                     question_embedding: list[float], top_k: int = 3): # type: ignore
   distance = FileEmbedding.embedding.cosine_distance(question_embedding)
   statement = (select(FileEmbedding.chunk_text, FileEmbedding.file_id,
                       FileEmbedding.chunk_index, File.name, distance.label("distance")
                       )
                       .join(File,
                             File.file_id == FileEmbedding.file_id)
                        .where(
                           File.standard_id == standard_id,
                           File.subject_id == subject_id
                        )
                        .order_by(distance)
                         .limit(top_k)
                )
   results = db.execute(statement).all()
   return results
