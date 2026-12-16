import os

import pandas as pd
from langchain_core.documents import Document
from langchain_chroma import Chroma
from langchain_text_splitters import CharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings

from helpers.config import ALL_GENRES
from .BaseController import BaseController


class MovieController(BaseController):

    def __init__(self):
        super().__init__()

        data_dir = os.path.join(self.project_dir, "data")

        self.movies = pd.read_csv(os.path.join(data_dir, "movies_with_posters.csv"))
        self.movies["large_poster"] = self.movies["poster_url"] + "&fife=w800"

        self.embedding_model = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

        with open(os.path.join(data_dir, "tagged_overview.txt"), "r", encoding="utf-8") as f:
            text = f.read()

        raw_documents = [Document(page_content=text)]
        text_splitter = CharacterTextSplitter(chunk_size=0, chunk_overlap=0, separator="\n")
        documents = text_splitter.split_documents(raw_documents)
        self.db_movies = Chroma.from_documents(
            documents=documents,
            embedding=self.embedding_model
        )

        self.all_genres = ALL_GENRES

    def retrieve_semantic_recommendations(
        self,
        query: str,
        genre: str = "All",
        initial_top_k: int = 50,
        final_top_k: int = 24
    ) -> pd.DataFrame:

        recs = self.db_movies.similarity_search_with_score(query, k=initial_top_k)
        movie_list = [int(doc.page_content.strip('"').split()[0]) for doc, _ in recs]
        movie_recs = self.movies[self.movies["id"].isin(movie_list)]

        if genre != "All" and genre in self.all_genres:
            movie_recs = movie_recs[movie_recs["genre_names"].apply(lambda genres: genre in genres)]

        return movie_recs.head(final_top_k)

    def recommend_movies(
        self,
        query: str,
        genre: str = None,
    ):

        recommendations = self.retrieve_semantic_recommendations(query, genre)
        results = []

        for _, row in recommendations.iterrows():
            overview = row["overview"]
            truncated_desc_split = overview.split()
            truncated_overview = " ".join(truncated_desc_split[:30]) + "..."

            caption = f"{row['original_title']} : {truncated_overview}"
            results.append((row["large_poster"], caption))
        return results
