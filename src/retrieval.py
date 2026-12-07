"""Retrieve evidence via Qdrant, not a custom search algorithm."""
from .embeddings import check_tokens


class QuestionInputError(ValueError):
    """The question is missing or exceeds the retrieval input budget."""


#retrieve_with_scores is a function that retrieves the most relevant documents from the vector store based on the input question. It checks the validity of the question and the number of documents to retrieve (k). If the question is valid, it uses the check_tokens function to ensure that the question does not exceed the token limit for embeddings. Finally, it calls the similarity_search_with_score method of the vector store to get the top k relevant documents along with their similarity scores.
def retrieve_with_scores(question, store, tokenizer, k=3):
    """Ambil hingga k kutipan terdekat untuk pertanyaan yang lolos batas masukan."""
    question = question.strip()
    if not question or len(question) > 1000:
        raise QuestionInputError("Enter a nonempty question of at most 1,000 characters.")
    if type(k) is not int or not 1 <= k <= 12:
        raise ValueError("k must be an integer between 1 and 12.")
    try:
        check_tokens(question, tokenizer) #128
    except ValueError as error:
        raise QuestionInputError(str(error)) from error
    return store.similarity_search_with_score(question, k=k) #cosine distance similarity_search_with_score is a method from QdrantVectorStore class in langchain_qdrant module


def retrieve(question, store, tokenizer, k=3):
    """Berikan kutipan ke alur tanya jawab. Skor tersedia lewat retrieve_with_scores."""
    return [document for document, _ in retrieve_with_scores(question, store, tokenizer, k)]
