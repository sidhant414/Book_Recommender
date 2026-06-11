from collections import namedtuple

# Config entity for Stage 0: Data Ingestion
DataIngestionConfig = namedtuple(
    "DataIngestionConfig",
    ["root_dir", "source_url", "local_data_file", "unzip_dir"],
)

# Config entity for Stage 1: Data Validation
DataValidationConfig = namedtuple(
    "DataValidationConfig",
    [
        "root_dir",
        "ingested_data_dir",
        "books_file",
        "ratings_file",
        "min_user_ratings",
        "min_book_ratings",
        "clean_data_file",
    ],
)

# Config entity for Stage 2: Data Transformation
DataTransformationConfig = namedtuple(
    "DataTransformationConfig",
    [
        "root_dir",
        "clean_data_file",
        "book_pivot_file",
        "book_names_file",
        "final_rating_file",
    ],
)

# Config entity for Stage 3: Model Trainer
ModelTrainerConfig = namedtuple(
    "ModelTrainerConfig",
    [
        "root_dir",
        "book_pivot_file",
        "model_file",
        "n_neighbors",
        "algorithm",
        "metric",
    ],
)

# Config entity for Recommendation Engine
ModelRecommendationConfig = namedtuple(
    "ModelRecommendationConfig",
    [
        "model_file",
        "book_pivot_file",
        "final_rating_file",
        "book_names_file",
        "n_recommendations",
    ],
)
