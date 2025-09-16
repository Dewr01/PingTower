from clickhouse_driver import Client
from backend.app.core.config import get_settings


def get_client() -> Client:
    s = get_settings()
    return Client(host=s.ch_host, port=s.ch_port, user=s.ch_user, password=s.ch_password, database=s.ch_db)


def ensure_schema():
    client = get_client()
    client.execute("""
        CREATE TABLE IF NOT EXISTS checks (
            endpoint_id UInt32,
            ok UInt8,
            status_code Nullable(Int32),
            response_time_ms Nullable(Float64),
            timestamp DateTime,
            error_message Nullable(String)
        ) ENGINE = MergeTree()
        PARTITION BY toYYYYMM(timestamp)
        ORDER BY (endpoint_id, timestamp)
    """)
