import sys

import pandas as pd

from src.book_recommender.entity.config_entity import DataTransformationConfig
from src.book_recommender.exception import BookRecommenderException
from src.book_recommender.logger import logger
from src.book_recommender.utils import create_directories, save_object


class DataTransformation:
    def __init__(self, config: DataTransformationConfig):
        self.config = config

    def initiate_data_transformation(self) -> None:
        """
        Builds a Book-Title × User-ID pivot table, extracts book names,
        and serializes book_pivot.pkl, book_names.pkl, and final_rating.pkl.
        """
        try:
            logger.info("Starting data transformation")
            create_directories([self.config.root_dir])

            clean_data = pd.read_csv(self.config.clean_data_file)
            logger.info(f"Loaded clean data: {clean_data.shape}")

            # ── Pivot Table: Book-Title × User-ID ────────────────────────────
            book_pivot = clean_data.pivot_table(
                index="Book-Title",
                columns="User-ID",
                values="Book-Rating",
            )
            book_pivot.fillna(0, inplace=True)
            logger.info(f"Book pivot table shape: {book_pivot.shape}")

            # ── Book Names list (index of pivot) ─────────────────────────────
            book_names = book_pivot.index.tolist()

            # ── Final Rating: deduplicated book metadata with cover URLs ─────
            final_rating = (
                clean_data
                .drop_duplicates("Book-Title")[
                    ["Book-Title", "Book-Author", "Year-Of-Publication",
                     "Publisher", "Image-URL-M"]
                ]
                .reset_index(drop=True)
            )

            # ── Serialize ────────────────────────────────────────────────────
            save_object(self.config.book_pivot_file, book_pivot)
            save_object(self.config.book_names_file, book_names)
            save_object(self.config.final_rating_file, final_rating)

            logger.info("Data transformation completed")
        except Exception as e:
            raise BookRecommenderException(e, sys)
