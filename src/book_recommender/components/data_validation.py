import os
import sys
import glob

import pandas as pd

from src.book_recommender.entity.config_entity import DataValidationConfig
from src.book_recommender.exception import BookRecommenderException
from src.book_recommender.logger import logger
from src.book_recommender.utils import create_directories


class DataValidation:
    def __init__(self, config: DataValidationConfig):
        self.config = config

    def _find_file(self, filename: str) -> str:
        """Recursively locates a file within the ingested data directory."""
        pattern = os.path.join(self.config.ingested_data_dir, "**", filename)
        matches = glob.glob(pattern, recursive=True)
        if not matches:
            raise FileNotFoundError(
                f"File '{filename}' not found under '{self.config.ingested_data_dir}'. "
                "Ensure data ingestion ran successfully."
            )
        return matches[0]

    def load_and_clean_data(self) -> pd.DataFrame:
        """Loads, filters, and merges the BX Books & Ratings CSVs."""
        try:
            books_path = self._find_file(self.config.books_file)
            ratings_path = self._find_file(self.config.ratings_file)

            logger.info(f"Loading books from: {books_path}")
            books = pd.read_csv(
                books_path,
                sep=";",
                encoding="latin-1",
                on_bad_lines="skip",
                low_memory=False,
            )
            books.columns = [
                "ISBN", "Book-Title", "Book-Author",
                "Year-Of-Publication", "Publisher",
                "Image-URL-S", "Image-URL-M", "Image-URL-L",
            ]

            logger.info(f"Loading ratings from: {ratings_path}")
            ratings = pd.read_csv(
                ratings_path,
                sep=";",
                encoding="latin-1",
                on_bad_lines="skip",
                low_memory=False,
            )
            ratings.columns = ["User-ID", "ISBN", "Book-Rating"]

            logger.info(f"Raw shapes — books: {books.shape}, ratings: {ratings.shape}")

            # Filter: keep only users with >= min_user_ratings
            user_counts = ratings["User-ID"].value_counts()
            active_users = user_counts[user_counts >= self.config.min_user_ratings].index
            ratings_filtered = ratings[ratings["User-ID"].isin(active_users)]
            logger.info(f"After user filter (>={self.config.min_user_ratings}): {ratings_filtered.shape}")

            # Filter: keep only books with >= min_book_ratings
            book_counts = ratings_filtered["ISBN"].value_counts()
            popular_books = book_counts[book_counts >= self.config.min_book_ratings].index
            ratings_filtered = ratings_filtered[ratings_filtered["ISBN"].isin(popular_books)]
            logger.info(f"After book filter (>={self.config.min_book_ratings}): {ratings_filtered.shape}")

            # Merge ratings with book metadata
            clean_data = ratings_filtered.merge(books, on="ISBN")
            logger.info(f"Merged clean data shape: {clean_data.shape}")

            return clean_data
        except Exception as e:
            raise BookRecommenderException(e, sys)

    def save_clean_data(self, data: pd.DataFrame) -> None:
        try:
            create_directories([os.path.dirname(self.config.clean_data_file)])
            data.to_csv(self.config.clean_data_file, index=False)
            logger.info(f"Clean data saved to: {self.config.clean_data_file}")
        except Exception as e:
            raise BookRecommenderException(e, sys)

    def initiate_data_validation(self) -> None:
        logger.info("Starting data validation")
        clean_data = self.load_and_clean_data()
        self.save_clean_data(clean_data)
        logger.info("Data validation completed")
