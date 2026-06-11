import sys

from src.book_recommender.configuration import AppConfiguration
from src.book_recommender.components.data_validation import DataValidation
from src.book_recommender.exception import BookRecommenderException
from src.book_recommender.logger import logger

STAGE_NAME = "Data Validation Stage"


class DataValidationPipeline:
    def __init__(self):
        pass

    def main(self):
        config = AppConfiguration()
        data_validation_config = config.get_data_validation_config()
        data_validation = DataValidation(config=data_validation_config)
        data_validation.initiate_data_validation()


if __name__ == "__main__":
    try:
        logger.info(f">>>>>> stage {STAGE_NAME} started <<<<<<")
        pipeline = DataValidationPipeline()
        pipeline.main()
        logger.info(f">>>>>> stage {STAGE_NAME} completed <<<<<<\n\nx==========x")
    except Exception as e:
        logger.exception(e)
        raise BookRecommenderException(e, sys)
