"""
app.py — Streamlit Book Recommender UI
=======================================
Layout
------
Sidebar  : Train Model button (runs all 4 pipeline stages)
Main     : Book selector dropdown + Show Recommendations button
           Displays top-5 recommended books in a 5-column grid with cover images
"""

import os

import streamlit as st

# ── Page configuration ─────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Book Recommender System",
    page_icon="📚",
    layout="wide",
)


# ── Cached helpers ─────────────────────────────────────────────────────────────
@st.cache_data(show_spinner=False)
def load_book_names():
    """Loads the list of book titles from serialized_objects/book_names.pkl."""
    try:
        from src.book_recommender.configuration import AppConfiguration
        from src.book_recommender.utils import load_object

        cfg = AppConfiguration()
        rec_cfg = cfg.get_model_recommendation_config()
        return load_object(rec_cfg.book_names_file)
    except Exception:
        return []


@st.cache_resource(show_spinner=False)
def get_recommender():
    """Instantiates the ModelRecommendation engine (artifacts loaded lazily)."""
    from src.book_recommender.configuration import AppConfiguration
    from src.book_recommender.components.model_recommendation import ModelRecommendation

    cfg = AppConfiguration()
    rec_cfg = cfg.get_model_recommendation_config()
    return ModelRecommendation(config=rec_cfg)


def model_is_trained() -> bool:
    return os.path.exists("artifacts/trained_model/model.pkl")


# ── Sidebar — Training ─────────────────────────────────────────────────────────
with st.sidebar:
    st.title("⚙️ Controls")
    st.markdown("---")
    st.markdown("### 🚀 Train the Model")
    st.markdown(
        "Downloads the BX-Books dataset, preprocesses it, and trains the KNN model. "
        "**Required before making recommendations.**"
    )

    if st.button("Train Model", use_container_width=True, type="primary"):
        from src.book_recommender.pipeline.stage_00_data_ingestion import DataIngestionPipeline
        from src.book_recommender.pipeline.stage_01_data_validation import DataValidationPipeline
        from src.book_recommender.pipeline.stage_02_data_transformation import DataTransformationPipeline
        from src.book_recommender.pipeline.stage_03_model_trainer import ModelTrainerPipeline

        stages = [
            ("📥 Data Ingestion", DataIngestionPipeline),
            ("🔍 Data Validation", DataValidationPipeline),
            ("🔄 Data Transformation", DataTransformationPipeline),
            ("🧠 Model Training", ModelTrainerPipeline),
        ]

        progress = st.progress(0, text="Starting pipeline…")
        try:
            for i, (label, PipelineClass) in enumerate(stages):
                progress.progress((i) * 25, text=f"Running: {label}…")
                PipelineClass().main()
                st.sidebar.success(f"✅ {label} done")
            progress.progress(100, text="Pipeline complete!")
            st.cache_data.clear()
            st.cache_resource.clear()
            st.success("🎉 Training completed! Refresh the page to see books.")
        except Exception as ex:
            st.error(f"❌ Pipeline failed: {ex}")

    st.markdown("---")
    if model_is_trained():
        st.success("✅ Model is trained and ready")
    else:
        st.warning("⚠️ Model not trained yet")


# ── Main content ───────────────────────────────────────────────────────────────
st.title("📚 Book Recommender System")
st.markdown("Powered by **K-Nearest Neighbours** on the Book-Crossing dataset.")
st.markdown("---")

book_names = load_book_names()

if not book_names:
    st.info(
        "No trained model found. Click **Train Model** in the sidebar to get started."
    )
else:
    selected_book = st.selectbox(
        "🔍 Select a book to get recommendations",
        options=book_names,
        index=0,
    )

    if st.button("📖 Show Recommendations", type="primary"):
        try:
            recommender = get_recommender()
            with st.spinner("Finding similar books…"):
                recommended_books, posters = recommender.recommend_books(selected_book)

            st.markdown("### 🌟 You might also like…")
            cols = st.columns(5)
            for col, title, poster in zip(cols, recommended_books, posters):
                with col:
                    if poster is not None:
                        st.image(poster, use_container_width=True)
                    else:
                        st.markdown(
                            "<div style='height:200px;background:#f0f0f0;"
                            "display:flex;align-items:center;justify-content:center;"
                            "border-radius:8px;font-size:12px;color:#888'>"
                            "No Cover</div>",
                            unsafe_allow_html=True,
                        )
                    st.markdown(
                        f"<p style='text-align:center;font-size:13px;"
                        f"font-weight:600;margin-top:4px'>{title}</p>",
                        unsafe_allow_html=True,
                    )
        except Exception as ex:
            st.error(f"Recommendation failed: {ex}")
