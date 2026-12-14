"""Application configuration loaded from environment variables / .env.local."""
from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(ROOT_DIR / ".env", ROOT_DIR / ".env.local"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # GCP
    gcp_project_id: str = "pso-query-benchmark"
    gcp_project_number: str = "815285974600"
    gcp_region: str = "us-west1"
    vertex_ai_location: str = "global"

    # AlloyDB Express
    alloydb_cluster: str = "aurarec-express-v2"
    alloydb_instance: str = "aurarec-primary"
    alloydb_instance_uri: str = (
        "projects/pso-query-benchmark/locations/us-west1/clusters/aurarec-express-v2/instances/aurarec-primary"
    )
    db_host: str = "c67f11c9-afaa-4b80-a226-94760c8ee739.a.us-west1.alloydb.s.cloud.goog"
    db_port: int = 5432
    db_name: str = "aurarec"
    db_user: str = "postgres"
    db_password: str = ""
    use_alloydb_connector: bool = False
    db_pool_min: int = 1
    db_pool_max: int = 8

    # GCS / Direct Iceberg Access
    gcs_bucket: str = "pso-query-benchmark-aurarec-usw1"
    iceberg_interactions_uri: str = (
        "gs://pso-query-benchmark-aurarec-usw1/iceberg/user_interaction_history"
    )
    iceberg_trends_uri: str = (
        "gs://pso-query-benchmark-aurarec-usw1/iceberg/regional_style_cuisine_trends"
    )
    store_uploaded_photos: bool = False

    # Vertex AI / AlloyDB AI (verified live on pso-query-benchmark + AlloyDB Express PG18, Dec 2026)
    # Pricing (global / 1M tokens): gemini-4-hydrogen ($1.50/$7.50) < gemini-4-neon ($3/$15) < gemini-4-argon/carbon ($4/$20, argon deprecated)
    gemini_vision_model: str = "gemini-4-neon"
    gemini_image_model: str = "gemini-3.1-flash-lite-image"
    alloydb_llm_model: str = "gemini-4-neon"
    alloydb_embedding_model: str = "gemini-embedding-2"
    embedding_dim: int = 768

    # Feature flags
    app_env: str = "development"
    enable_live_weather: bool = True
    enable_smart_batching: bool = True
    smart_batch_group_size: int = 50


@lru_cache
def get_settings() -> Settings:
    return Settings()
