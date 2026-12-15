# AlloyDB Express Hackathon — Friction Log (Category 5)

- **Project:** AuraRec AI — 3-Page Serverless Multimodal Personal Style, Cuisine & Lifestyle Recommendation Platform (`/for-you`, `/lookbook`, `/`)
- **GCP Project:** `pso-query-benchmark` · **Region:** `us-west1` (`us-west1-a`)
- **Cluster / Instance:** `aurarec-express-v2` / `aurarec-primary` *(note: original `aurarec-express` hit F14)*
- **Cloud Run Revision:** `aurarec-api-00006-jb4` (`us-west1`, `min-instances=0`, `1 vCPU / 1 GiB`, `google-cloud-alloydb-connector` mTLS)
- **Engine:** `PostgreSQL 18.4` (`google_ml_integration 1.6.5`, `alloydb_scann 0.1.4`, `pg_textsearch 1.0.0`, `google_columnar_engine 1.0`, `postgis 3.6.4`)
- **Active Models:** `gemini-4-neon` (Vision + SQL `ai.generate` / Smart-Batch `ai.if`), `gemini-3.5-flash-lite` (interactive scalar SQL), `gemini-3.1-flash-lite-image` (Virtual Try-On + picker for `3.1-flash-image` / `gemini-nano-banana-3`), `gemini-embedding-2` (768-dim MRL multimodal)
- **gcloud CLI:** `Google Cloud SDK 594.0.1` (`alpha 2026.11.21`)
- **Date Tested:** December 13–14, 2026
- **Total Verified Findings:** **18** (`1 Critical · 6 High · 7 Medium · 4 Low`)

> **First — what was genuinely awesome:**
> - **3-second cluster creation + 3-second primary instance creation (6s total!)** with all 9 database flags (Columnar Engine, Direct Iceberg Access, AI Query Engine, Smart Batching, Preview AI Functions, ScaNN inline filtering, IAM Auth) applied in one shot without restarting.
> - **All 8 extensions enabled cleanly in seconds** (`vector`, `alloydb_scann`, `google_ml_integration`, `google_columnar_engine`, `pg_textsearch`, `rum`, `postgis`, `pg_trgm`) and `pg_am` immediately showed `scann`, `bm25`, and `iceberg`!
> - **Zero `create_model()` boilerplate** — `gemini-3.5-flash-lite`, **`gemini-4-neon`**, **`gemini-4-hydrogen`**, `gemini-embedding-001`, and multimodal `gemini-embedding-2` (including `ai.image_embedding()`!) worked out of the box once `roles/aiplatform.user` was granted to the AlloyDB service agent.
> - **Smart Batching** (`google_ml_integration.enable_ai_function_acceleration = on`) visibly rewrote `EXPLAIN` to `Custom Scan (AIFunctionApply)` and reduced planner cost by **9×** at 36 rows (`4.5M → 500K`), **12.5×** at 50 rows (`6.25M → 500K`), and **25×** at 100 rows (`~12.5M → 500,045`) with zero SQL changes — enabling our offline Top-100 Lookbook precompute (`38.7 ms` warm DB reads, **~600× faster** than live AI inference!).

---

## Summary of Issues Encountered

| ID | Area | Severity | Short Summary |
| :-: | :--- | :-: | :--- |
| **F1** | Provisioning / CLI | Medium | `--cpu-count=2` rejected on Express creation, contradicting both `--help` (min `2`) and guide (`1–2 vCPUs`) |
| **F2** | Provisioning / CLI | Low | `--enable-express` missing from GA `gcloud alloydb`; `clusters create` rejects `--labels` |
| **F3** | AI Functions / Models | **High** | Retired models (`gemini-2.5-flash`, `gemini-2.5-flash-lite`) still listed as `GOOGLE_AVAILABLE` in `model_info_view` and fail with HTTP 404 |
| **F4** | AI Functions / Embeddings | **High** | `ai.text_embedding(..., out_dimensions => 768)` and `ai.image_embedding(..., out_dimensions => 768)` ignore `out_dimensions` and return 3072 dims |
| **F5** | AI Functions / Batching | **High** | `AIFunctionApply` & array overloads (`llm_expr_tvf`) incur a **flat ~20.0s fixed overhead** per invocation (6 rows = 20.9s, 50 rows = 20.97s!) |
| **F6** | AI Functions / Planner | **High** | Wrapping a table in `FROM (SELECT ... LIMIT n)` silently disables `AIFunctionApply` (falls back to row-by-row `Subquery Scan`) |
| **F7** | AI Functions / Cold Start | Medium | First Vertex AI function call on a fresh PostgreSQL session incurs an identical ~20.0s cold init; subsequent warm scalar calls run in 207–854ms |
| **F8** | ScaNN / PG 18 | Medium | `CREATE INDEX ... USING scann` on `vector(3072)` timed out on 50 rows on 1-vCPU Express (works instantly on `vector(768)` + opclass mismatch in docs) |
| **F9** | Networking / Public DNS | Low | `networkInfo.publicDnsName` returns a trailing dot (`.`) and exhibited one transient `ConnectionTimeout` right after a cancelled AI query |
| **F10** | Provisioning / Regions | Low | Express preview unavailable in `us-central1` / `us-east1` where existing clusters & buckets often live |
| **F11** | CLI Ergonomics | Low | `gcloud alloydb` lacks a `flags list` subcommand; discovering exact PG 18 flags requires calling the `supportedDatabaseFlags` REST API |
| **F12** | Direct Iceberg / IAM | **High** | Direct Iceberg reads GCS using the **per-cluster SA** (`c-...@gcp-sa-alloydb`), NOT the project-level `service-<NUM>@gcp-sa-alloydb` agent |
| **F13** | Direct Iceberg / DDL | Medium | `CREATE TABLE ... USING iceberg` silently succeeds on nullability mismatches and fails only on first `SELECT` (`nullable in Postgres, required in Iceberg`) |
| **F14** | Direct Iceberg / Columnar | **Critical** | `google_columnar_engine_add('<iceberg>', force_foreground => true)` spawns 2 workers on 1-vCPU Express, wedges PG while `state=READY`, and stalls `instances restart` (6+ min) |
| **F15** | Provisioning / Flags | Medium | Warm-pool 6s Express creation returns `READY` with default flags (`columnar=off`, `preview_ai=off`), then silently restarts ~55s later to apply configured flags |
| **F16** | AI Functions / Models | **High** | `model_info_view` only lists **deprecated `gemini-4-argon`** (\$4/\$20, routes to Carbon) and omits GA **`gemini-4-neon`** (\$3/\$15) & **`gemini-4-hydrogen`** (\$1.50/\$7.50), even though all three work natively in `ai.*()` |
| **F17** | Vertex AI / Gemini 4 | Medium | Gemini 4 rejects `thinking_level=MINIMAL`/`NONE` & `thinking_budget=0`, returns empty text on small `max_output_tokens`, gives opaque `400` on `IMAGE` modality; `gemini-nano-banana-3` rejects `temperature` |
| **F18** | App Integration / Async | Medium | Sync `pg8000` AlloyDB Connector inside `async def` FastAPI routes stalls uvicorn event loop (`2.99s → 255 ms` after `to_thread` + projection + LRU); request-time `ai.*` (`23.1s`) demands offline Smart-Batch precompute (`38.7 ms`) |

---

## Detailed Findings & Repro Steps

### F1. `--cpu-count=2` rejected when creating an Express instance (docs & `--help` conflict)
- **Severity:** Medium
- **Steps to reproduce:**
  ```bash
  gcloud alpha alloydb instances create aurarec-primary \
    --cluster=aurarec-express --region=us-west1 \
    --instance-type=PRIMARY --cpu-count=2 --enable-public-dns
  ```
- **Actual error (Request ID `7a90c08e43090ff4`):**
  ```text
  ERROR: (gcloud.alpha.alloydb.instances.create) INVALID_ARGUMENT: The request was invalid:
  only cpu_count of 1 is supported when creating an instance belonging to an Express cluster
  fieldViolations: [{field: machine_config.cpu_count}]
  ```
- **Why confusing:** The hackathon guide says `1–2 vCPUs`, AND `gcloud alpha alloydb instances create --help` explicitly says `where CPU_COUNT can be one of: 2, 4, 8, 16, 32, 64, 96, 128` (doesn't even list `1`!).
- **Workaround:** Pass `--cpu-count=1`.
- **What we wish worked better:** Update `--help` and Express docs to state `1` is required at create time (and explain how/if to scale to `2` via `instances update`), or allow `--cpu-count=2` directly on creation.

### F2. `--enable-express` only in `alpha`/`beta` track + missing `--labels` on cluster create
- **Severity:** Low
- **Steps to reproduce:**
  - `gcloud alloydb clusters create --help` (SDK 594.0.1) has no `--enable-express` flag; users without `beta` installed must discover `alpha` or install `beta`.
  - Passing `--labels=app=aurarec,hackathon=alloydb-express` to `gcloud alpha alloydb clusters create` failed with `unrecognized arguments: --labels=...`, while `instances create` accepted the exact same `--labels` flag.
- **What we wish worked better:** Support `--labels` consistently on both `clusters create` and `instances create`, and emit a friendlier pointer if a user forgets `--alpha`/`--beta`.

### F3. Retired `gemini-2.5-*` models still advertised as `GOOGLE_AVAILABLE` in `google_ml.model_info_view`
- **Severity:** High (most documentation & tutorials hardcode `model_id => 'gemini-2.5-flash'`)
- **Steps to reproduce:**
  ```sql
  -- Step 1: Check available models
  SELECT model_id, model_availability FROM google_ml.model_info_view
  WHERE model_id LIKE 'gemini-2.5%';
  -- Returns: gemini-2.5-flash | GOOGLE_AVAILABLE, gemini-2.5-flash-lite | GOOGLE_AVAILABLE

  -- Step 2: Call ai.if() with that exact model_id
  SELECT ai.if(prompt => 'Is linen breathable in summer?', model_id => 'gemini-2.5-flash');
  ```
- **Actual error (~105–119ms):**
  ```text
  Resource not found for the prediction request.
  DETAIL: NotFound: error reading response body from VertexAI: status code: 404,
  message "{\n \"error\": {\n \"code\": 404, ...
  ```
- **Workaround:** Omit `model_id` (uses `google_ml_integration.default_llm_model = gemini-3.5-flash-lite`, which succeeded in **588ms**!) or explicitly pass `gemini-3.5-flash`.
- **What we wish worked better:** Either filter deprecated/unavailable regional models out of `GOOGLE_AVAILABLE` in `model_info_view` (e.g., mark `DEPRECATED` / `UNAVAILABLE_IN_REGION`), or auto-alias retired model IDs with a `NOTICE` and include the exact model URL + active default in the error `HINT`.

### F4. `out_dimensions => 768` ignored by `ai.text_embedding()` and `ai.image_embedding()`
- **Severity:** High (breaks `vector(768)` columns and `scann` index creation unexpectedly!)
- **Steps to reproduce:**
  ```sql
  SELECT vector_dims(ai.text_embedding(
      model_id => 'gemini-embedding-001',
      content => 'emerald linen dress',
      out_dimensions => 768
  )::vector);
  -- Actual result: 3072 (expected: 768!)

  SELECT vector_dims(ai.text_embedding(
      model_id => 'gemini-embedding-2',
      content => 'emerald linen dress',
      out_dimensions => 768
  )::vector);
  -- Actual result: 3072 (expected: 768!)

  SELECT vector_dims(ai.image_embedding(
      model_id => 'gemini-embedding-2',
      image => '<base64_jpeg>',
      mimetype => 'image/jpeg',
      out_dimensions => 768
  )::vector);
  -- Actual result: 3072 (expected: 768!)
  ```
- **Workaround:** Wrapped both calls in SQL helper functions using Matryoshka truncation + unit normalization:
  `l2_normalize(subvector(ai.text_embedding('gemini-embedding-2', p_content, 768)::vector, 1, 768))`
- **What we wish worked better:** Pass `outputDimensionality` from `out_dimensions` through to the Vertex AI request payload (or raise a clear warning if a model ignores it). This also cuts wire payload and memory usage by 4× on 1-vCPU Express!

### F5. `AIFunctionApply` & array batch overloads (`llm_expr_tvf`) have a flat ~20.0s fixed overhead per operator invocation
- **Severity:** High (causes ~20s timeouts when `statement_timeout='15s'` and hurts latency on small interactive top-K OLTP queries, even though actual parallel LLM execution takes only ~1 second!)
- **Controlled Empirical Measurements on `aurarec-primary` (warm session, `gemini-3.5-flash-lite`):**

  ![Smart Batching Flat O(1) Scaling Curve and Live Benchmarks](docs/images/live-benchmarks-chart.png)

  | Mode | Rows | Total Latency | ms / row | Plan Node |
  | :--- | ---: | ---: | ---: | :--- |
  | `AIFunctionApply` (`accel=on`) | 6 | **20,921 ms** | 3,487 ms | `Custom Scan (AIFunctionApply)` |
  | `AIFunctionApply` (`accel=on`) | 12 | **20,805 ms** | 1,734 ms | `Custom Scan (AIFunctionApply)` |
  | `AIFunctionApply` (`accel=on`, run 1) | 36 | **21,035 ms** | 584 ms | `Custom Scan (AIFunctionApply)` |
  | `AIFunctionApply` (`accel=on`, run 2) | 36 | **21,027 ms** | 584 ms | `Custom Scan (AIFunctionApply)` |
  | `AIFunctionApply` (`accel=on`) | 50 | **20,974 ms** | **420 ms** | `Custom Scan (AIFunctionApply)` |
  | Warm Scalar (`accel=off`) | 6 | **3,803 ms** | 634 ms | `Bitmap Heap Scan + Filter` |
  | Warm Scalar (`accel=off`, extrap.) | 50 | ~31,694 ms | 634 ms | `Bitmap Heap Scan + Filter` |

- **Key Diagnostic Clue:** Notice **every single invocation** takes `~20,000 ms + ~900 ms` — identical to the `20,650 ms` first-call scalar cold start (F7) and the `20,066 ms` timeout on `ai.if(prompts text[])` / `ai.rank(prompts text[])` / `ai.generate(prompts text[])` (`google_ml.llm_expr_tvf`). The actual parallel inference across 50 rows completes in **<1 second**! This strongly suggests a fixed ~20s connection/DNS/fallback timeout (e.g., IPv6→IPv4 or gRPC/metadata handshake) whenever a fresh ML-agent channel is initialized for a batch operator!
- **Real Impact on Our App:** Originally, Stage 5 ran 6 separate `AIFunctionApply` invocations on 3–6 row top-K pools → `152.9s` end-to-end. Switching to **Adaptive Smart Batching** (`accel=off` when `rows ≤ 25`, `accel=on` for bulk scans `> 25`) dropped full Best-Combo E2E latency to **41.5s** (3.7× faster), while 50-row bulk Smart Batching achieved a **1.51× measured speedup** (and fixing the 20s init would turn 50 rows into **~1s = 30× speedup!!**).
- **What we wish worked better:** (1) Investigate & eliminate the ~20s fixed channel setup delay in `llm_expr_tvf` / `AIFunctionApply` (and reuse the session's warm ML-agent connection); (2) Make the query planner's cost model keep scalar execution when estimated rows are small (e.g. `≤ 10`).

### F6. Wrapping a table in `FROM (SELECT ... LIMIT n)` silently prevents `AIFunctionApply`
- **Severity:** High (common pattern when filtering top-K vector search or paginated subsets!)
- **Steps to reproduce:**
  ```sql
  SET google_ml_integration.enable_ai_function_acceleration = on;

  -- Does NOT trigger AIFunctionApply (emits Subquery Scan + row-by-row Filter):
  EXPLAIN SELECT item_id FROM (
      SELECT item_id, title, subtitle FROM catalog_items WHERE domain = 'dress' LIMIT 36
  ) s WHERE ai.if(prompt => 'Breathable? ' || title || ' - ' || subtitle);

  -- DOES trigger Custom Scan (AIFunctionApply)!
  EXPLAIN SELECT item_id FROM catalog_items
  WHERE item_id = ANY(ARRAY['drs-001', ...])
    AND ai.if(prompt => 'Breathable? ' || title || ' - ' || subtitle);
  ```
- **Workaround:** Use a flat table query (`WHERE domain = ...` or `WHERE item_id = ANY(...)`) instead of a `LIMIT` subquery.
- **What we wish worked better:** Support inserting `AIFunctionApply` above `Subquery Scan` / `Limit` / CTE nodes (especially vector-search top-K CTEs!).

### F7. First Vertex AI call on a fresh connection has a ~20.0s cold start
- **Severity:** Medium
- **Observed:** `Warmup 1-row scalar: 20,650 ms` on a brand-new PG backend session (`SELECT ai.if(prompt => 'Is cotton a fabric?')`), and `20,803 ms` for the very first `hybrid_search` in a fresh pool; every subsequent warm call on that same session ran in **207–854 ms** (`ai.text_embedding`: 207ms; `ai.if`: 588ms; `ai.rank`: 610ms; `ai.analyze_sentiment`: 771ms).
- **Workaround:** Reuse warm pooled connections (`psycopg_pool`) and set `statement_timeout >= 45s` for the first RPC after pool creation or auto-pause wake.
- **What we wish worked better:** Pre-warm the `google_ml_integration` ML-agent channel when the connection/instance starts (likely the same root cause as F5!).

### F8. ScaNN `vector(3072)` index build timed out on 50 rows + opclass/AM naming mismatch in community examples
- **Severity:** Medium
- **Observation:**
  1. `CREATE INDEX ... USING scann (v cosine) WITH (num_leaves = 5)` on a 50-row temp table of `vector(3072)` timed out after 15s on 1-vCPU Express, whereas `vector(768)` on 90 rows completed in under 1 second!
  2. Public snippets frequently write `USING alloydb_scann (embedding vector_cosine_ops)`, whereas the live `pg_am` / `pg_opclass` names are `USING scann (embedding cosine)` (`l2`, `dot_product`, `cosine`).
  3. Similarly, `ai.extract()` returns `text` (not `jsonb`), requiring defensive JSON parsing in callers.
- **Workaround:** Truncated & L2-normalized to `vector(768)`, inspected `pg_am` & `pg_opclass`, and used `USING scann (embedding cosine) WITH (num_leaves = 8)` with `SET scann.enable_index_with_insufficient_data = on`.
- **What we wish worked better:** Return an instant informative error/warning if `scann` training on 3072-dim vectors with 1 vCPU is slow/memory-bound, and consider shipping a `jsonb` return option (or direct cast note) for `ai.extract()`.

### F9. Public DNS trailing dot & transient connection timeout
- **Severity:** Low
- **Observation:**
  - `gcloud alpha alloydb instances describe --format="value(networkInfo.publicDnsName)"` outputs a trailing FQDN dot (`...us-west1.alloydb.s.cloud.goog.`), which can trip TLS SNI / certificate verification in some client libraries unless stripped (`.rstrip(".")`).
  - We also hit one `psycopg.errors.ConnectionTimeout` (30s timeout) immediately after cancelling a stalled `ai.*` query; reconnecting ~1.5 min later succeeded in **438ms** while `state` stayed `READY`.
- **Workaround:** Strip the trailing `.` in config and implement retry with exponential backoff in `app/db.py` (which also smoothly handles AlloyDB Express's ~20s auto-pause wake!).

### F10. Express region preview availability vs. existing project assets
- **Severity:** Low
- **Observation:** Existing AlloyDB clusters and staging GCS buckets in `pso-query-benchmark` were in `us-central1`, while Express preview required `us-west1` (US). For Direct Iceberg Access, co-locating the GCS bucket and Cloud Run service in `us-west1` avoids cross-region latency and egress.
- **What we wish worked better:** Expand Express to `us-central1` / `us-east1` (and surface supported Express regions directly in the `gcloud` error message / `--help`).

### F11. No `gcloud alloydb flags list` subcommand for discovering PG 18 AI/Iceberg flags
- **Severity:** Low
- **Observation:** Running `gcloud alpha alloydb flags list` fails (`Invalid choice: 'flags'`). Discovering exact flag names like `google_ml_integration.enable_ai_function_acceleration` and `google_ml_integration.enable_preview_ai_functions` required curling `https://alloydb.googleapis.com/v1beta/.../supportedDatabaseFlags` with an ADC token.
- **What we wish worked better:** Add `gcloud alloydb flags list --region=... --database-version=POSTGRES_18` (matching `gcloud sql flags list`).

### F12. Direct Iceberg Access authenticates with a per-cluster service account, not the project-level AlloyDB service agent
- **Severity:** High (blocks first Iceberg read with 403 even after following standard AlloyDB IAM instructions)
- **Steps to reproduce:** Grant `roles/storage.objectViewer` to `service-815285974600@gcp-sa-alloydb.iam.gserviceaccount.com`, create a `USING iceberg` table, and query it.
- **Actual error (`[iceberg_tableam_handler.cc:256]`):**
  ```text
  PERMISSION_DENIED: c-391553837035-e74d8108@gcp-sa-alloydb.iam.gserviceaccount.com
  does not have storage.objects.list access to the Google Cloud Storage bucket.
  ```
- **Workaround:** Fetch the cluster-specific SA via `gcloud alpha alloydb clusters describe <CLUSTER> --format="value(serviceAccountEmail)"` and grant `roles/storage.objectViewer` to that principal (automated in `scripts/attach_iceberg.py`).
- **What we wish worked better:** Call out the exact `clusters describe --format="value(serviceAccountEmail)"` command prominently in Express Direct Iceberg docs and print `serviceAccountEmail` in `clusters create` output.

### F13. `CREATE TABLE ... USING iceberg` defers strict `NOT NULL` validation until first `SELECT`
- **Severity:** Medium
- **Steps to reproduce:** Create an Iceberg v2 table with PyIceberg `NestedField(..., required=True)`, then run `CREATE TABLE ... (event_id BIGINT, ...) USING iceberg WITH (uri = 'gs://...')` (omitting `NOT NULL`). DDL succeeds; first `SELECT COUNT(*)` fails with:
  ```text
  ERROR: [iceberg_tableam_handler.cc:256] Failed to read Iceberg table metadata:
  INVALID_ARGUMENT: Column event_id is nullable in Postgres, but required in Iceberg
  ```
- **Workaround:** Add explicit `NOT NULL` to every Iceberg `required=true` column in DDL (`db/03_iceberg_tables.sql`).
- **What we wish worked better:** Support schema inference (e.g., `CREATE TABLE t USING iceberg WITH (uri = '...')` without manual column mirroring), or validate nullability eagerly at `CREATE TABLE` time and report *all* mismatched columns at once.

### F14. `google_columnar_engine_add('<iceberg>', force_foreground => true)` hangs 1-vCPU AlloyDB Express & stalls `instances restart`
- **Severity:** **Critical (P0)**
- **Cluster / Instance / Op ID:** `projects/pso-query-benchmark/locations/us-west1/clusters/aurarec-express/instances/aurarec-primary` (UID `7a9f71d1-661a-42f0-9fa7-e28e5eeb9a2f`), stuck restart op `operation-1797220423890-6628ffcf2f47a-f7368b8e-162b8a72`
- **Steps to reproduce:**
  1. On a 1-vCPU Express instance (`google_columnar_engine.enabled=on`, `enable_iceberg_reads=on`, `memory_size_in_mb=400`), create a 50,000-row (1.0 MB Parquet) `USING iceberg` table.
  2. Run `SELECT google_columnar_engine_add('iceberg_user_interactions', force_foreground => true);`.
- **Observed Cloud Logging (exact last log line before total hang at `2026-12-14T03:48:06Z`):**
  ```text
  2026-12-14 03:48:06.538 UTC [8957][client backend]:
  LOG: [parallel_population_utils.cc:60] ######## population/refresh worker count 2
  ```
  After that line: (a) the client query hung indefinitely; (b) zero new PostgreSQL logs (even autovacuum heartbeats stopped!); (c) all new `psycopg` & AlloyDB Connector connections timed out; (d) `instances describe` still reported `state: READY, reconciling: false`; (e) issuing `gcloud alpha alloydb instances restart` ran for >6 minutes and **failed with `error: "an internal error has occurred"`**!
- **Workaround:** Do **not** call `google_columnar_engine_add(..., force_foreground => true)` on Iceberg tables in 1-vCPU Express! Direct `SELECT` queries ALREADY execute via **`Custom Scan (columnar scan)`** (`Columnar cache search mode: native`) natively — verified on fresh `aurarec-express-v2`: `COUNT(*)` on 50,000 rows in **513 ms**, filtered aggregate in **301.5 ms**, `SELECT 1` afterward in **56 ms**!
- **What we wish worked better:** (1) Cap parallel population workers to `1` (or guard/reject `force_foreground => true` on 1-vCPU Iceberg tables if it deadlocks or OOMs); (2) Detect wedged postmaster in health checks (reflect `UNHEALTHY` instead of `READY`) and ensure `instances restart` force-terminates stuck nodes cleanly within ~60s.

### F15. Warm-pool 6s Express provisioning reports `READY` before `databaseFlags` are applied, then restarts ~55s later
- **Severity:** Medium (breaks automated IaC / init scripts that run DDL immediately after `instances create`)
- **Steps to reproduce:** Run `gcloud alpha alloydb instances create ... --database-flags=google_columnar_engine.enabled=on,google_columnar_engine.enable_iceberg_reads=on,google_ml_integration.enable_preview_ai_functions=on` (returns `READY` in 3s!). Immediately connect and run `CREATE TABLE ... USING iceberg` or `SHOW google_columnar_engine.enabled`.
- **Actual behavior (sampled every 5s on `aurarec-express-v2`):**
  - `t=0s` to `t=50s`: `google_columnar_engine.enabled = off`, `enable_iceberg_reads = off`, `enable_preview_ai_functions = off` → `FeatureNotSupported: Iceberg tables are not supported when google_columnar_engine.enabled is off`!
  - `t=55s`: `FATAL: the database system is shutting down` (async restart to apply flags).
  - `~t=80s`: Reconnected with all configured flags `on` and `USING iceberg` working immediately.
- **Workaround:** Poll `pg_settings` until restart-requiring flags read `on` before running Iceberg/preview-AI DDL.
- **What we wish worked better:** Either document this warm-pool async flag-reconciliation window clearly, add a `--wait-for-flags` flag, or report `reconciling: true` until requested flags are actually active in PostgreSQL.

### F16. `google_ml.model_info_view` only lists deprecated `gemini-4-argon` (\$4/\$20) and omits cheaper GA `gemini-4-neon` & `gemini-4-hydrogen`
- **Severity:** **High** (steers developers selecting Gemini 4 from AlloyDB's own registry onto a deprecated, 25%–167% more expensive model, and hides thinking-model latency trade-offs for scalar SQL)
- **Steps to reproduce:**
  ```sql
  -- Step 1: Discover Gemini 4 models in AlloyDB's official catalog view
  SELECT model_id, model_availability FROM google_ml.model_info_view
  WHERE model_id LIKE 'gemini-4%';
  -- Actual result: ONLY `gemini-4-argon` (deprecated on Vertex AI; auto-routes to gemini-4-carbon at $4/$20 per 1M tokens!)
  -- Missing: `gemini-4-neon` ($3/$15 GA) and `gemini-4-hydrogen` ($1.50/$7.50 GA)!

  -- Step 2: Invoke unlisted GA models directly with ZERO create_model()
  SELECT ai.if(prompt => 'Is emerald linen breathable in Austin summer?', model_id => 'gemini-4-neon');
  SELECT ai.if(prompt => 'Is emerald linen breathable in Austin summer?', model_id => 'gemini-4-hydrogen');
  -- Both SUCCEED natively!
  ```
- **Live Benchmark & Global Pricing Comparison (`pso-query-benchmark`, `global` endpoint, Dec 14, 2026):**

  | Model ID | In `model_info_view`? | Status | Global Price (in / out per 1M) | Live SQL `ai.if()` | Live Vision (`avatar_maya`) | Notes |
  | :--- | :---: | :--- | ---: | ---: | ---: | :--- |
  | `gemini-4-hydrogen` | No | GA *(free tier)* | **\$1.50 / \$7.50** | 4,021 ms | 4.92 s (LOW) | Cheapest Gemini 4; accurate `Deep Autumn` |
  | **`gemini-4-neon`** *(active)* | No | **GA** | **\$3.00 / \$15.00** | 3,521 ms *(22.0s cold)* | 3.82 s / 7.10 s (LOW) | **25% cheaper than Argon**; `ai.classify` 4.38s, `ai.generate` 5.03s, `ai.rank` 5.20s |
  | `gemini-4-argon` | **Yes (only one!)** | **Deprecated** | \$4.00 / \$20.00 | 2,053 ms | 2.99 s / 4.27 s (LOW) | Routes to `gemini-4-carbon` (\$4/\$20) |
  | `gemini-3.5-flash-lite` | Yes *(default)* | GA | Low-cost | **797 ms** | 865 ms | 4.4× faster for high-fanout scalar SQL; less accurate color-season vision (`bright_spring` vs `Deep Autumn`) |

  *(Note: Non-global regional Vertex AI endpoints incur an additional ~10% uplift; we pin `VERTEX_AI_LOCATION=global`.)*
- **Why this matters:** Paired with **F3** (retired `gemini-2.5-*` still listed as `GOOGLE_AVAILABLE`), `google_ml.model_info_view` is out of sync in *both* directions — advertising dead models while hiding newer, cheaper GA Gemini 4 models! Furthermore, AlloyDB's `ai.*()` functions currently have no `thinking_level` parameter to bound Gemini 4 reasoning latency inside scalar SQL (so `ai.if` / `ai.rank` take `3.5–5.2s` vs `797 ms` on `gemini-3.5-flash-lite`).
- **Workaround:** Implemented a **tiered model strategy** directly via explicit `model_id => 'gemini-4-neon'` for high-value reasoning (Vision 12-season photo analysis, SQL `ai.generate()` Day Plans, offline 100-row Smart Batching `ai.if()`), while leaving AlloyDB's fast `gemini-3.5-flash-lite` default (`797 ms`) for latency-sensitive interactive scalar SQL fanout on `/`.
- **What we wish worked better:** (1) Sync `google_ml.model_info_view` dynamically with live Vertex AI GA/deprecation status (adding `gemini-4-neon`, `gemini-4-hydrogen`, `gemini-4-carbon`, marking `gemini-4-argon` deprecated); (2) Expose an optional `model_params => '{"thinking_level": "LOW"}'` (and relative cost/latency tier metadata) in `ai.if`/`ai.rank`/`ai.generate` + `model_info_view`.

### F17. Gemini 4 `thinking_level` / silent token exhaustion / opaque `IMAGE` error + `gemini-nano-banana-3` `temperature` rejection
- **Severity:** Medium (causes silent empty strings and confusing generic `400 INVALID_ARGUMENT` errors during model upgrades)
- **Steps to reproduce & actual errors (Vertex AI `global`, `google-genai` SDK):**
  1. **Gemini 4 thinking floor:** Passing `thinking_config=ThinkingConfig(thinking_level="MINIMAL")`, `"NONE"`, or `thinking_budget=0` to `gemini-4-hydrogen`, `gemini-4-neon`, or `gemini-4-argon` fails with `400 INVALID_ARGUMENT` (minimum supported level is `"LOW"`). Worse, leaving default thinking on with a compact JSON budget (`max_output_tokens=160`) causes internal thinking tokens to consume the entire budget and return **HTTP 200 with empty `response.text`** instead of a clear finish-reason error.
  2. **Opaque `IMAGE` modality rejection on Gemini 4:** Requesting `response_modalities=["TEXT", "IMAGE"]` against `gemini-4-neon`/`hydrogen`/`argon` returns a generic `400 INVALID_ARGUMENT: Request contains an invalid argument` without indicating that Gemini 4 is text/vision-only and image output requires dedicated image models (`gemini-3.1-flash-lite-image`, `gemini-3.1-flash-image`, or `gemini-nano-banana-3`).
  3. **`gemini-nano-banana-3` rejects `temperature`:** Including `temperature=0.4` (valid on `gemini-3.1-flash-lite-image` and `gemini-3.1-flash-image`) fails on `gemini-nano-banana-3` with:
     ```text
     400 INVALID_ARGUMENT: temperature is not supported for this model
     ```
- **Live Virtual Try-On Image Model Benchmark (`avatar_maya.jpg` + `drs-049.jpg`, 2-image multimodal edit):**
  - **`gemini-3.1-flash-lite-image`** *(active default)*: **3.71 s** raw (`896×1195`, **3.1× faster** than `gemini-2.5-flash-image`!), **5.27 s** live Cloud Run e2e incl. GCS + AlloyDB persistence.
  - `gemini-3.1-flash-image`: **8.10 s** (`896×1195`, sharper destination skyline detail).
  - `gemini-2.5-flash-image` *(removed)*: **11.0–12.3 s** (avg **11.4 s**).
  - `gemini-nano-banana-2.1`: **13.96 s** (`896×1200`).
  - `gemini-nano-banana-3`: **15.34 s** (`864×1152`, requires omitting `temperature`).
- **Workaround:** Configured `vision.py` with `thinking_level="LOW"` + `max_output_tokens=1536` (with robust empty-text guard), defaulted `tryon.py` to `gemini-3.1-flash-lite-image` with a live 3-model picker in `/lookbook`, and conditionally stripped `temperature` for `gemini-nano-banana-3`.
- **What we wish worked better:** (1) Return descriptive `400` messages naming supported `thinking_level` values and supported `response_modalities` (e.g., pointing to `gemini-3.1-flash-lite-image`); (2) Separate `max_thinking_tokens` from visible `max_output_tokens` so structured JSON responses aren't silently truncated to `""`; (3) Clearly advertise accepted generation parameters (`temperature`) in model metadata.

### F18. Sync `pg8000` AlloyDB Python Connector stalls FastAPI `async def` loop + Production Precompute Pattern for `ai.*`
- **Severity:** Medium (caused **2.99 s** cached Try-On modal lookups and blocked concurrent static/image loads on 1-vCPU Cloud Run; also surfaced the key UX architectural lesson for `ai.*()` on AlloyDB Express)
- **Root Cause & Observed Impact (Cloud Run `aurarec-api`, single-worker uvicorn, `google-cloud-alloydb-connector` + `pg8000`):**
  1. Official Cloud Run + AlloyDB Python Connector quickstarts default to synchronous `pg8000` connections. Calling a sync `get_conn()` directly inside an `async def` FastAPI endpoint (e.g., `POST /api/v1/lookbook/try-on`) alongside `SELECT *` (pulling `vector(768)` embeddings + PostGIS geography + multi-hundred-KB base64 images) blocked the entire asyncio event loop — turning a simple cached DB lookup into **2,990 ms** and starving concurrent `/try-on/{id}/image` static fetches!
  2. Independently, running the full 16-feature request-time `ai.*` pipeline on every user page load takes **23.14 s warm** (41.55 s cold/pytest) — great for a developer SQL studio, far too slow for an interactive consumer lookbook.
- **Workaround & Verified Speedups:**
  - Offloaded sync `pg8000` DB blocks with `asyncio.to_thread(...)`, replaced `SELECT *` with explicit non-vector column projections, added a 48-item in-memory LRU cache (`_TRYON_IMG_CACHE`) + skipped `?t=Date.now()` cache-busting on cache hits → cached Try-On dropped from **2,990 ms → 255–383 ms** (**7.8×–11.7× faster**, `165 ms` WAN JPEG)!
  - Adopted an **Offline Smart-Batch Precompute → Instant Storefront** architecture (`db/05_precomputed_lookbook.sql`): precompute **Top 100** recommendations per `(user, travel_plan)` into `user_precomputed_recommendations` (**1,000 rows** across 4 stored profiles × 10 home/travel contexts) using 100-row **`Custom Scan (AIFunctionApply)`** (`cost=500044.06..500045.05`, **25× lower** than `~12.5M` row-by-row!), and recompute on-demand when a user switches to a new GPS location or plans future travel (**913 ms – 1.38 s** warm HTAP!). Consumer reads on `/for-you` and `/lookbook` now run in **38.7 ms DB** (`36 ms` Miami trip switch, `22 ms` audit log) — **~600× faster** than request-time AI!
- **What we wish worked better:** (1) Highlight `asyncio.to_thread` or `AsyncConnector` + `asyncpg` prominently in AlloyDB Express + FastAPI Cloud Run quickstarts (with warnings against blocking `pg8000` inside `async def`); (2) Ship a built-in reference guide or materialized-view refresh pattern pairing `AIFunctionApply` Smart Batching with scheduled/event-driven precomputed recommendation tables for sub-50ms serving.

---

## Addendum: Verified Live Integration Suite Summary
- `pytest -v tests/test_api.py`: **5 / 5 PASSED** (`76.3s` total including cold session init)
  - Multipart photo upload + Gemini Vision (`gemini-3.5-flash-lite`) + **in-DB `ai.image_embedding('gemini-embedding-2')`** + 3-way multimodal RRF + PostGIS: **5.99 s**
  - In-DB catalog enrichment (`ai.classify` + `ai.extract` + `ai.summarize`, 2 rows / 6 LLM calls): **4.80 s**
  - Live OLTP feedback + `ai.analyze_sentiment()`: **771 ms** (`positive`)
  - Full 13-feature Best-Combo recommendation (Austin preset, all 3 domains, all 5 `ai.*` functions + `EXPLAIN`): **41.55 s** *(down from 152.99 s before Adaptive Smart Batching — **3.7× faster**!)*
  - 50-row Smart Batching (`AIFunctionApply`) vs. warm scalar: **20.97 s** vs. **31.69 s est.** (**1.51× faster**; flat O(1) curve!)
- **Live Cloud Run (`https://aurarec-api-815285974600.us-west1.run.app`, rev `aurarec-api-00002-mvc`) + Direct Iceberg GCS: 5 / 5 PASSED**
  - `GET /api/v1/health`: `healthy`, `alloydb_python_connector` pooled connect **1.2 ms**, `iceberg_ready: true` (`iceberg_user_interactions` + `iceberg_regional_trends`)
  - Direct Iceberg GCS Parquet (`Custom Scan (columnar scan)`): `50,000` rows `COUNT(*)` in **513 ms**, filtered aggregate in **301.5 ms**
  - Warm Hybrid Search (`POST /api/v1/catalog/search`): **492 ms** HTTP (**397.8 ms** DB incl. live `gemini-embedding-2` + ScaNN + BM25 RRF)
  - Full 15-feature Best Combo (`POST /api/v1/recommend`): `direct_iceberg_gcs` live with `iceberg_insight` trend lifts & cohort CTR on every card
  - Multipart photo upload (`POST /api/v1/recommend/upload`, Miami): **5.76 s** (Gemini Vision + in-DB `ai.image_embedding('gemini-embedding-2')` + PostGIS + Direct Iceberg HTAP)
- **Live Cloud Run Rev `aurarec-api-00006-jb4` (3-Page App + `gemini-4-neon` + `gemini-3.1-flash-lite-image` + 120 Items): ALL PASSED (0 Console Errors Across `/for-you`, `/lookbook`, `/`)**
  - Catalog expansion: **120 / 120 embedded** (`30` new items embedded in **30.9 s**), **86 photorealistic editorial JPEGs** (`4.04 MiB`) + 4 studio portraits + dynamic SVG fallback, 4 curated purchase/booking links per item
  - Precomputed Top-100 Lookbook & `/for-you` Persona Review (**1,000 stored rows** across 4 profiles × 10 home/future-travel plans):
    - Warm Top-100 DB read: **38.7 ms** (`36 ms` DB / `189 ms` e2e switching to Maya's Miami trip; `60 ms` DB / `208 ms` e2e Ranked 100 table; **~600× faster** than `23.14 s` warm live AI pipeline!)
    - Recorded Activity & Batch Audit (`/api/v1/lookbook/profiles/{id}/activity`): **22 ms** DB
    - Warm Future-Travel Top-100 HTAP recompute (120 items ScaNN+BM25+PostGIS+50K Iceberg+atomic 100-row insert): **913 ms – 1.38 s** (`priya` Miami `913 ms`, `liam` SF `936 ms`, `aarav` Chicago `944 ms`, Austin `1,016 ms`, SF `1,301 ms`, `priya` NYC `1,378 ms`)
    - **100-Row Smart Batching offline precompute (`maya-patel::home`):** **42.7 s** (cold + HTAP + 100-row `ai.if()` + Top-100 write); stored `EXPLAIN`: `Custom Scan (AIFunctionApply) (cost=500044.06..500045.05 rows=33 width=9)` over `rows=100` (**25× lower** planner cost vs `~12.5M` row-by-row!)
    - Live Virtual Try-On (`gemini-3.1-flash-lite-image`, zero `gemini-2.5` remaining anywhere): **3.71 s** raw / **5.27 s** full Cloud Run e2e incl. GCS + DB write (`5.38 s` HTTP), **255–383 ms** cached modal lookup (`165 ms` WAN LRU JPEG), 6/6 cached renders upgraded to `gemini-3.1-flash-lite-image`
    - Live `gemini-4-neon` verification: `POST /api/v1/analyze-photo` → `Deep Autumn` (100% accurate vs `bright_spring` on 3.5-flash-lite); SQL `ai.if` **3,521 ms**, `ai.classify` **4,376 ms**, `ai.generate` **5,027 ms**, `ai.rank` **5,198 ms** — **25% cheaper** than deprecated `gemini-4-argon`
    - Real-Time Studio (`/`): warm 16-feature Best Combo **23.14 s**; live 3-way Iceberg HTAP join **583.7 ms**; `0` console errors and `0` failed network requests verified via Playwright across `/for-you`, `/lookbook`, `/`
