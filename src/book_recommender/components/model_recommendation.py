import sys
from io import BytesIO
from typing import List, Optional, Tuple

import requests
from PIL import Image

from src.book_recommender.entity.config_entity import ModelRecommendationConfig
from src.book_recommender.exception import BookRecommenderException
from src.book_recommender.logger import logger
from src.book_recommender.utils import load_object


class ModelRecommendation:
    def __init__(self, config: ModelRecommendationConfig):
        self.config = config
        self._model = None
        self._book_pivot = None
        self._final_rating = None
        self._book_names = None

    def _load_artifacts(self) -> None:
        """Lazily loads all serialized artifacts on first call."""
        if self._model is None:
            logger.info("Loading recommendation artifacts")
            self._model = load_object(self.config.model_file)
            self._book_pivot = load_object(self.config.book_pivot_file)
            self._final_rating = load_object(self.config.final_rating_file)
            self._book_names = load_object(self.config.book_names_file)
            logger.info("Artifacts loaded successfully")

    def fetch_poster(self, book_title: str) -> Optional[Image.Image]:
        """Fetches the cover image for a book from the stored URL."""
        try:
            match = self._final_rating[
                self._final_rating["Book-Title"] == book_title
            ]
            if match.empty:
                return None
            image_url = match.iloc[0]["Image-URL-M"]
            response = requests.get(image_url, timeout=5)
            response.raise_for_status()
            return Image.open(BytesIO(response.content))
        except Exception:
            return None

    def recommend_books(
        self, book_name: str
    ) -> Tuple[List[str], List[Optional[Image.Image]]]:
        """
        Returns the top-N recommended book titles and their cover images.

        Parameters
        ----------
        book_name : str
            Title of the query book (must exist in the training data).

        Returns
        -------
        recommended_books : list of str
        posters           : list of PIL.Image or None
        """
        try:
            self._load_artifacts()

            if book_name not in self._book_pivot.index:
                raise ValueError(
                    f"Book '{book_name}' not found in the dataset. "
                    "Please choose a book from the dropdown."
                )

            book_idx = self._book_pivot.index.get_loc(book_name)
            book_vector = self._book_pivot.iloc[book_idx].values.reshape(1, -1)
            distances, indices = self._model.kneighbors(book_vector)

            recommended_books: List[str] = []
            posters: List[Optional[Image.Image]] = []

            # indices[0][0] is the query book itself — skip it
            for idx in indices[0][1: self.config.n_recommendations + 1]:
                title = self._book_pivot.index[idx]
                recommended_books.append(title)
                posters.append(self.fetch_poster(title))

            return recommended_books, posters
        except Exception as e:
            raise BookRecommenderException(e, sys)
