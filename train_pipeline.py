"""
train_pipeline.py
-----------------
Runs the full ML training pipeline sequentially:
  Stage 0 → Data Ingestion
  Stage 1 → Data Validation
  Stage 2 → Data Transformation
  Stage 3 → Model Trainer
"""

from src.book_recommender.logger import logger
from src.book_recommender.pipeline.stage_00_data_ingestion import DataIngestionPipeline
from src.book_recommender.pipeline.stage_01_data_validation import DataValidationPipeline
from src.book_recommender.pipeline.stage_02_data_transformation import DataTransformationPipeline
from src.book_recommender.pipeline.stage_03_model_trainer import ModelTrainerPipeline

STAGES = [
    ("Data Ingestion Stage", DataIngestionPipeline),
    ("Data Validation Stage", DataValidationPipeline),
    ("Data Transformation Stage", DataTransformationPipeline),
    ("Model Trainer Stage", ModelTrainerPipeline),
]

for stage_name, PipelineClass in STAGES:
    try:
        logger.info(f">>>>>> stage {stage_name} started <<<<<<")
        pipeline = PipelineClass()
        pipeline.main()
        logger.info(f">>>>>> stage {stage_name} completed <<<<<<\n\nx==========x")
    except Exception as e:
        logger.exception(e)
        raise e
