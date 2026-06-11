import os
import sys
import yaml
import pickle
from pathlib import Path
from src.book_recommender.logger import logger
from src.book_recommender.exception import BookRecommenderException


def read_yaml(path_to_yaml: Path) -> dict:
    """Reads a YAML file and returns its contents as a dictionary."""
    try:
        with open(path_to_yaml) as yaml_file:
            content = yaml.safe_load(yaml_file)
        logger.info(f"YAML file loaded successfully from: {path_to_yaml}")
        return content
    except Exception as e:
        raise BookRecommenderException(e, sys)


def create_directories(path_to_directories: list, verbose: bool = True):
    """Creates a list of directories if they do not already exist."""
    for path in path_to_directories:
        os.makedirs(path, exist_ok=True)
        if verbose:
            logger.info(f"Created directory at: {path}")


def save_object(file_path: str, obj) -> None:
    """Serializes an object to a pickle file."""
    try:
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, "wb") as f:
            pickle.dump(obj, f)
        logger.info(f"Object saved to: {file_path}")
    except Exception as e:
        raise BookRecommenderException(e, sys)


def load_object(file_path: str):
    """Deserializes an object from a pickle file."""
    try:
        with open(file_path, "rb") as f:
            obj = pickle.load(f)
        logger.info(f"Object loaded from: {file_path}")
        return obj
    except Exception as e:
        raise BookRecommenderException(e, sys)
