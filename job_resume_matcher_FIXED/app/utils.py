import re
import nltk
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from nltk.corpus import stopwords

nltk.download("stopwords", quiet=True)
stop_words = set(stopwords.words("english"))

def clean_text(text):
    text = re.sub(r"[^a-zA-Z0-9\s]", "", text.lower())
    tokens = text.split()
    tokens = [t for t in tokens if t not in stop_words]
    return " ".join(tokens)

def extract_text_from_file(file):
    if file.filename.endswith(".txt"):
        return file.read().decode("utf-8", errors="ignore")
    # Placeholder for PDF/DOCX - extend later
    return file.read().decode("utf-8", errors="ignore") if hasattr(file, "read") else "Could not extract text"

def match_resumes_to_job(job_description, resumes):
    if not resumes:
        return []
    
    job_clean = clean_text(job_description)
    resume_texts = [clean_text(r.content) for r in resumes]
    
    vectorizer = TfidfVectorizer()
    all_texts = [job_clean] + resume_texts
    tfidf_matrix = vectorizer.fit_transform(all_texts)
    
    similarities = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:]).flatten()
    
    matches = sorted(
        [(resumes[i].id, round(float(similarities[i]) * 100, 2)) for i in range(len(resumes))],
        key=lambda x: x[1],
        reverse=True
    )
    return matches
