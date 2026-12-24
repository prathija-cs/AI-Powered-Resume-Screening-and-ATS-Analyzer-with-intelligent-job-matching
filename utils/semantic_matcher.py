from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


# Load the Sentence-BERT model once when Flask starts.
model = SentenceTransformer("all-MiniLM-L6-v2")


def calculate_semantic_similarity(resume_text, job_description):
    """
    Calculate semantic similarity between a resume
    and a job description.

    Returns a percentage between 0 and 100.
    """

    if not resume_text.strip() or not job_description.strip():
        return 0

    resume_embedding = model.encode(
        [resume_text],
        normalize_embeddings=True
    )

    job_embedding = model.encode(
        [job_description],
        normalize_embeddings=True
    )

    similarity = cosine_similarity(
        resume_embedding,
        job_embedding
    )[0][0]

    similarity_percentage = round(
        float(similarity) * 100
    )

    # Keep the result between 0 and 100.
    similarity_percentage = max(
        0,
        min(100, similarity_percentage)
    )

    return similarity_percentage

