from setuptools import setup, find_packages

setup(
    name="book_recommender",
    version="0.1.0",
    author="Book Recommender",
    description="End-to-End Book Recommender System using KNN",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    python_requires=">=3.7",
    install_requires=[
        "streamlit",
        "numpy",
        "pandas",
        "scikit-learn",
        "scipy",
        "requests",
        "PyYAML",
        "Pillow",
    ],
)
