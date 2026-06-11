import os
import sys
import zipfile
import urllib.request

from src.book_recommender.entity.config_entity import DataIngestionConfig
from src.book_recommender.exception import BookRecommenderException
from src.book_recommender.logger import logger
from src.book_recommender.utils import create_directories


class DataIngestion:
    def __init__(self, config: DataIngestionConfig):
        self.config = config

    def download_data(self) -> None:
        """Downloads the dataset ZIP from the configured source URL."""
        try:
            source_url = self.config.source_url
            local_data_file = self.config.local_data_file
            create_directories([os.path.dirname(local_data_file)])
            logger.info(f"Downloading data from: {source_url}")
            urllib.request.urlretrieve(source_url, local_data_file)
            logger.info(f"Data downloaded successfully to: {local_data_file}")
        except Exception as e:
            raise BookRecommenderException(e, sys)

    def extract_zip_file(self) -> None:
        """Extracts the downloaded ZIP file to the configured directory."""
        try:
            unzip_dir = self.config.unzip_dir
            create_directories([unzip_dir])
            with zipfile.ZipFile(self.config.local_data_file, "r") as zip_ref:
                zip_ref.extractall(unzip_dir)
            logger.info(f"Data extracted to: {unzip_dir}")
        except Exception as e:
            raise BookRecommenderException(e, sys)

    def initiate_data_ingestion(self) -> None:
        logger.info("Starting data ingestion")
        self.download_data()
        self.extract_zip_file()
        logger.info("Data ingestion completed")
