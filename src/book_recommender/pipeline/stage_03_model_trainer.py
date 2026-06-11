import sys

from src.book_recommender.configuration import AppConfiguration
from src.book_recommender.components.model_trainer import ModelTrainer
from src.book_recommender.exception import BookRecommenderException
from src.book_recommender.logger import logger

STAGE_NAME = "Model Trainer Stage"


class ModelTrainerPipeline:
    def __init__(self):
        pass

    def main(self):
        config = AppConfiguration()
        model_trainer_config = config.get_model_trainer_config()
        model_trainer = ModelTrainer(config=model_trainer_config)
        model_trainer.initiate_model_training()


if __name__ == "__main__":
    try:
        logger.info(f">>>>>> stage {STAGE_NAME} started <<<<<<")
        pipeline = ModelTrainerPipeline()
        pipeline.main()
        logger.info(f">>>>>> stage {STAGE_NAME} completed <<<<<<\n\nx==========x")
    except Exception as e:
        logger.exception(e)
        raise BookRecommenderException(e, sys)
