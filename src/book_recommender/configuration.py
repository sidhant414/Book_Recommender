import sys
from pathlib import Path

from src.book_recommender.utils import read_yaml, create_directories
from src.book_recommender.entity.config_entity import (
    DataIngestionConfig,
    DataValidationConfig,
    DataTransformationConfig,
    ModelTrainerConfig,
    ModelRecommendationConfig,
)
from src.book_recommender.exception import BookRecommenderException
from src.book_recommender.logger import logger

CONFIG_FILE_PATH = Path("config.yaml")


class AppConfiguration:
    def __init__(self, config_filepath: Path = CONFIG_FILE_PATH):
        try:
            self.config = read_yaml(config_filepath)
            create_directories([self.config["artifacts_root"]])
        except Exception as e:
            raise BookRecommenderException(e, sys)

    def get_data_ingestion_config(self) -> DataIngestionConfig:
        config = self.config["data_ingestion"]
        create_directories([config["root_dir"]])
        return DataIngestionConfig(
            root_dir=config["root_dir"],
            source_url=config["source_url"],
            local_data_file=config["local_data_file"],
            unzip_dir=config["unzip_dir"],
        )

    def get_data_validation_config(self) -> DataValidationConfig:
        config = self.config["data_validation"]
        create_directories([config["root_dir"]])
        return DataValidationConfig(
            root_dir=config["root_dir"],
            ingested_data_dir=config["ingested_data_dir"],
            books_file=config["books_file"],
            ratings_file=config["ratings_file"],
            min_user_ratings=config["min_user_ratings"],
            min_book_ratings=config["min_book_ratings"],
            clean_data_file=config["clean_data_file"],
        )

    def get_data_transformation_config(self) -> DataTransformationConfig:
        config = self.config["data_transformation"]
        create_directories([config["root_dir"], "artifacts/serialized_objects"])
        return DataTransformationConfig(
            root_dir=config["root_dir"],
            clean_data_file=config["clean_data_file"],
            book_pivot_file=config["book_pivot_file"],
            book_names_file=config["book_names_file"],
            final_rating_file=config["final_rating_file"],
        )

    def get_model_trainer_config(self) -> ModelTrainerConfig:
        config = self.config["model_trainer"]
        create_directories([config["root_dir"]])
        return ModelTrainerConfig(
            root_dir=config["root_dir"],
            book_pivot_file=config["book_pivot_file"],
            model_file=config["model_file"],
            n_neighbors=config["n_neighbors"],
            algorithm=config["algorithm"],
            metric=config["metric"],
        )

    def get_model_recommendation_config(self) -> ModelRecommendationConfig:
        config = self.config["model_recommendation"]
        return ModelRecommendationConfig(
            model_file=config["model_file"],
            book_pivot_file=config["book_pivot_file"],
            final_rating_file=config["final_rating_file"],
            book_names_file=config["book_names_file"],
            n_recommendations=config["n_recommendations"],
        )
