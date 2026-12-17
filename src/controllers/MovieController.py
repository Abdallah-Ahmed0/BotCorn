import os
import ast

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from helpers.config import ALL_GENRES
from .BaseController import BaseController


class MovieController(BaseController):

    def __init__(self):
        super().__init__()

        data_dir = os.path.join(self.project_dir, "data")

        self.movies = pd.read_csv(os.path.join(data_dir, "movies_with_posters.csv"))
        self.movies["overview"] = self.movies["overview"].fillna("")
        self.movies["original_title"] = self.movies["original_title"].fillna("Unknown title")
        self.movies["poster_url"] = self.movies["poster_url"].fillna("")
        self.movies["large_poster"] = self.movies["poster_url"].apply(
            lambda url: url + ("&" if "?" in url else "?") + "w=800"
            if url else ""
        )
        self.movies["genre_names"] = self.movies["genre_names"].apply(
            self._parse_genres
        )

        search_text = (
            self.movies["original_title"].fillna("")
            + " "
            + self.movies["overview"].fillna("")
            + " "
            + self.movies["genre_names"].apply(
                lambda genres: " ".join(genres)
            )
        )
        self.vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            max_features=50000,
        )
        self.search_matrix = self.vectorizer.fit_transform(search_text)

        self.all_genres = ALL_GENRES

    @staticmethod
    def _parse_genres(value):
        if isinstance(value, list):
            return value
        try:
            parsed = ast.literal_eval(str(value))
            return parsed if isinstance(parsed, list) else []
        except (ValueError, SyntaxError):
            return []

    def retrieve_semantic_recommendations(
        self,
        query: str,
        genre: str = "All",
        initial_top_k: int = 50,
        final_top_k: int = 24
    ) -> pd.DataFrame:
        if not query or not query.strip():
            movie_recs = self.movies.copy()
        else:
            query_vector = self.vectorizer.transform([query])
            scores = cosine_similarity(query_vector, self.search_matrix).ravel()
            candidate_count = min(initial_top_k, len(self.movies))
            candidate_indices = scores.argsort()[::-1][:candidate_count]
            movie_recs = self.movies.iloc[candidate_indices].copy()

        if genre and genre != "All" and genre in self.all_genres:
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
            truncated_overview = " ".join(truncated_desc_split[:30])
            if len(truncated_desc_split) > 30:
                truncated_overview += "..."

            caption = f"{row['original_title']} : {truncated_overview}"
            results.append((row["large_poster"], caption))
        return results
