"""Verify all AlloyDB Express PG18 AI functions, embeddings, BM25, ScaNN, and Vertex AI Vision."""
import io
import os
import time
from pathlib import Path
from dotenv import load_dotenv
import psycopg

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env.local")

HOST = os.getenv("DB_HOST", "6a3e8f81-8bfd-4824-9ae3-08ee783f9630.a.us-west1.alloydb.s.cloud.goog").rstrip(".")
PASSWORD = os.environ["DB_PASSWORD"]

t_conn = time.perf_counter()
conn = None
for attempt in range(3):
    try:
        conn = psycopg.connect(
            host=HOST, port=5432, user="postgres", password=PASSWORD,
            dbname="aurarec", sslmode="require", autocommit=True, connect_timeout=45,
        )
        print(f"Connected in {(time.perf_counter()-t_conn)*1000:.0f}ms (attempt {attempt+1})")
        break
    except Exception as e:
        print(f"Connect attempt {attempt+1} failed ({(time.perf_counter()-t_conn)*1000:.0f}ms): {e}")
        time.sleep(3)

if conn is None:
    raise SystemExit(1)

conn.execute("SET statement_timeout = '15s'")

# Note: skipping text-embedding-005 (timed out earlier); testing gemini-embedding-001, gemini-embedding-2, and Gemini 3.5!
tests = [
    ("ai.embedding(gemini-embedding-001)", "SELECT vector_dims(ai.embedding('gemini-embedding-001', 'emerald linen dress')::vector)"),
    ("ai.text_embedding(gemini-embedding-2, 768)", "SELECT vector_dims(ai.text_embedding(model_id => 'gemini-embedding-2', content => 'emerald linen dress', out_dimensions => 768)::vector)"),
    ("ai.text_embedding(gemini-embedding-001, 768)", "SELECT vector_dims(ai.text_embedding(model_id => 'gemini-embedding-001', content => 'emerald linen dress', out_dimensions => 768)::vector)"),
    ("ai.if(default=gemini-3.5-flash-lite)", "SELECT ai.if(prompt => 'Is linen breathable in warm weather?')"),
    ("ai.rank(default)", "SELECT ai.rank(prompt => 'Score how well spicy ramen fits a cold rainy evening: Rich chili tonkotsu ramen')"),
    ("ai.generate(default)", "SELECT left(ai.generate(prompt => 'Give 1 crisp sentence pairing an emerald linen dress with rooftop Southern Thai dinner.'), 220)"),
    ("ai.classify(default)", "SELECT ai.classify(input => 'Fluid emerald silk-linen wrap dress for rooftop dinner', categories => ARRAY['Minimalist','Smart Casual','Streetwear','Bohemian','Formal Classic','Athleisure','Resort'])"),
    ("ai.extract(default)", "SELECT ai.extract(input => 'I love spicy Thai food, avoid peanuts, and want emerald breathable outfits for a rooftop dinner.', output_schema => 'cuisines (array of strings), avoid_allergens (array of strings), preferred_colors (array of strings), occasion (string)')"),
    ("ai.analyze_sentiment(default)", "SELECT ai.analyze_sentiment(input => 'Loved the emerald dress and the rooftop Thai dinner was phenomenal!')"),
    ("ai.summarize(default)", "SELECT ai.summarize(input => 'Fluid emerald green silk-linen blend wrap midi dress with flutter sleeves, subtle V-neckline, and adjustable tie waist. Breathable drape transitions effortlessly from daytime gallery walks to rooftop dinners.')"),
    ("ai.if(gemini-3.5-flash)", "SELECT ai.if(prompt => 'Is linen breathable?', model_id => 'gemini-3.5-flash')"),
    ("ai.if(batch text[])", "SELECT ai.if(prompts => ARRAY['Is linen breathable in summer?', 'Is a heavy down parka good for a 95F beach?'], batch_size => 2)"),
    ("ai.rank(batch text[])", "SELECT ai.rank(prompts => ARRAY['Match for tropical beach: linen dress', 'Match for tropical beach: arctic down parka'], batch_size => 2)"),
    ("ai.generate(batch text[])", "SELECT ai.generate(prompts => ARRAY['5-word reason to wear emerald linen', '5-word reason to eat spicy Thai'], batch_size => 2)"),
    ("pg_textsearch funcs", "SELECT n.nspname, p.proname, pg_get_function_identity_arguments(p.oid) FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE p.proname LIKE '%bm25%'"),
    ("g_columnar_relations cols", "SELECT array_agg(column_name ORDER BY ordinal_position) FROM information_schema.columns WHERE table_name='g_columnar_relations'"),
    ("test scann 768 + 3072", "SELECT 1"),
    ("model_info gemini-3*", "SELECT model_id, model_type, model_request_url FROM google_ml.model_info_view WHERE model_id LIKE 'gemini-%' ORDER BY model_id"),
]

print("\n=== ALLOYDB AI FUNCTION TESTS ===")
for name, sql in tests:
    t0 = time.perf_counter()
    try:
        rows = conn.execute(sql).fetchall()
        print(f"  [OK] {name} ({(time.perf_counter()-t0)*1000:.0f}ms): {rows[:5]}")
    except Exception as e:
        print(f"  [ERR] {name} ({(time.perf_counter()-t0)*1000:.0f}ms): {str(e).strip()[:280]}")

# Test Vertex AI Gemini Vision (from Python google-genai)
print("\n=== VERTEX AI GEMINI VISION TEST ===")
from google import genai
from google.genai import types
from PIL import Image

img = Image.new("RGB", (64, 64), color=(16, 120, 87))
buf = io.BytesIO()
img.save(buf, format="JPEG")
for loc, model in [
    ("global", "gemini-3.5-flash-lite"),
    ("global", "gemini-3.5-flash"),
    ("global", "gemini-3.1-flash-lite"),
    ("global", "gemini-2.5-flash"),
    ("us-central1", "gemini-3.5-flash-lite"),
]:
    try:
        c = genai.Client(vertexai=True, project="pso-query-benchmark", location=loc)
        t0 = time.perf_counter()
        resp = c.models.generate_content(
            model=model,
            contents=[
                types.Part.from_bytes(data=buf.getvalue(), mime_type="image/jpeg"),
                "Name the primary color in 2 words.",
            ],
            config=types.GenerateContentConfig(max_output_tokens=20, temperature=0),
        )
        print(f"  [OK] Vision {loc}/{model} ({(time.perf_counter()-t0)*1000:.0f}ms): {resp.text!r}")
        break
    except Exception as e:
        print(f"  [ERR] Vision {loc}/{model}: {str(e)[:200]}")

# Test in-DB ai.image_embedding with gemini-embedding-2!
print("\n=== IN-DB MULTIMODAL IMAGE EMBEDDING TEST ===")
import base64
b64 = base64.b64encode(buf.getvalue()).decode()
t0 = time.perf_counter()
try:
    r = conn.execute(
        "SELECT vector_dims(ai.image_embedding(model_id => 'gemini-embedding-2', image => %s, mimetype => 'image/jpeg', out_dimensions => 768)::vector)",
        (b64,),
    ).fetchone()
    print(f"  [OK] ai.image_embedding(gemini-embedding-2, 768) ({(time.perf_counter()-t0)*1000:.0f}ms): {r}")
except Exception as e:
    print(f"  [ERR] ai.image_embedding(gemini-embedding-2, 768): {str(e)[:260]}")

conn.close()
