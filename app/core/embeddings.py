# from sentence_transformers import SentenceTransformer

# model = SentenceTransformer("all-MiniLM-L6-v2")


# def generate_embeddings(chunks: list[str]) -> list[list[float]] :
#     if not chunks : return []

#     embeddings = model.encode(chunks, batch_size=8, show_progress_bar=False, 
#                  convert_to_numpy=True, normalize_embeddings=True)

#     return embeddings.tolist()             


from google import genai
from app.core.config import settings

client = genai.Client(api_key=settings.GOOGLE_API_KEY)

def generate_embeddings(chunks: list[str]) -> list[list[float]] :
    if not chunks :
        return []
    embeddings = []

    for chunk in chunks :
    
        response = client.models.embed_content(
            model="gemini-embedding-2",
            contents=chunk,
            config={"output_dimensionality": 768})  
        
        #return [item.values for item in response.embeddings]
        embeddings.append(response.embeddings[0].values)
    return embeddings  



def test_embeddings():

    texts = [
        "Tax transformation involves improving tax operations using technology.",
        "REST APIs allow applications to communicate over HTTP.",
        "Python is a programming language."
    ]

    for text in texts:

        response = client.models.embed_content(
            model="gemini-embedding-2",
            contents=text,
            config={"output_dimensionality": 768}
        )

        vector = response.embeddings[0].values

        print("\nText:", text)
        print("First 10 values:", vector[:10])