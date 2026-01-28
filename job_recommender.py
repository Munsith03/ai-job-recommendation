import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Sample job dataset
data = {
    "job_role": [
        "AI Engineer",
        "Data Scientist",
        "Machine Learning Engineer",
        "Cloud Engineer",
        "Software Engineer"
    ],
    "skills": [
        "python machine learning deep learning ai",
        "python statistics machine learning data analysis",
        "python machine learning tensorflow keras",
        "aws cloud docker kubernetes devops",
        "java spring boot sql"
    ]
}

df = pd.DataFrame(data)

def recommend_jobs(user_skills):
    corpus = df["skills"].tolist()
    corpus.append(user_skills)

    vectorizer = TfidfVectorizer()
    tfidf_matrix = vectorizer.fit_transform(corpus)

    similarity_scores = cosine_similarity(tfidf_matrix[-1], tfidf_matrix[:-1])[0]

    df["match_percentage"] = (similarity_scores * 100).round(2)
    return df.sort_values(by="match_percentage", ascending=False)
