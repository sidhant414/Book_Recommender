import sys

from scipy.sparse import csr_matrix
from sklearn.neighbors import NearestNeighbors

from src.book_recommender.entity.config_entity import ModelTrainerConfig
from src.book_recommender.exception import BookRecommenderException
from src.book_recommender.logger import logger
from src.book_recommender.utils import create_directories, load_object, save_object


class ModelTrainer:
    def __init__(self, config: ModelTrainerConfig):
        self.config = config

    def initiate_model_training(self) -> None:
        """
        Converts the book pivot table to a sparse CSR matrix and trains
        a KNN model (NearestNeighbors, brute-force) saved as model.pkl.
        """
        try:
            logger.info("Starting model training")
            create_directories([self.config.root_dir])

            book_pivot = load_object(self.config.book_pivot_file)
            logger.info(f"Book pivot loaded: {book_pivot.shape}")

            # Convert to Sparse Matrix
            book_sparse = csr_matrix(book_pivot)
            logger.info("Converted pivot table to sparse CSR matrix")

            # Train KNN model
            model = NearestNeighbors(
                n_neighbors=self.config.n_neighbors,
                algorithm=self.config.algorithm,
                metric=self.config.metric,
            )
            model.fit(book_sparse)
            logger.info(
                f"KNN model trained — neighbors={self.config.n_neighbors}, "
                f"algorithm={self.config.algorithm}, metric={self.config.metric}"
            )

            save_object(self.config.model_file, model)
            logger.info(f"Model saved to: {self.config.model_file}")
            logger.info("Model training completed")
        except Exception as e:
            raise BookRecommenderException(e, sys)
