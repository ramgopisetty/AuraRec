# AlloyDB Express Hackathon — Requirements & Options Reference

> **Source Guide:** [AlloyDB Express Hackathon — Participant Guide](https://serve-dot-zipline.googleplex.com/asset/861f9ad3-bd75-5e60-8c84-b05830e0e9a9/#links)

---

## 1. Event Overview

| Item | Details |
| :--- | :--- |
| **Event** | AlloyDB Express Hackathon |
| **Open To** | Database Specialist CE & GCC Teams |
| **Dates** | Monday, Dec 7 – Monday, Dec 14, 2026 |
| **Submission Deadline** | **Dec 14, 2026 at 11:59 PM PT** |
| **Format** | Self-paced (offline, over a full week); **solo participation allowed** |
| **Goal** | Build an app on **AlloyDB Express** using any AI coding agent (Jetski, Antigravity, Claude Code, Codex, etc.) to try **AlloyDB Express**, **AlloyDB AI**, and **Direct Iceberg Access** hands-on |
| **Prizes** | Cash/monetary prizes across **5 categories**, plus bragging rights across CE & GCC and a spot at the live **Demo Slam** |

---

## 2. How It Works

1. **Sign Up Early:** Fill out the **Registration Form** (linked on the Participant Guide) to receive updates, office hours invites, and the submission link.
2. **Build on Your Own Schedule:** The hackathon runs offline over a full week (Dec 7–14) so you can fit it around customer work. Solo entries are welcome.
3. **Get Support:** Join the **AlloyDB Express Hackathon Chat space** to ask questions, get unstuck, and catch office hours.
4. **Submit:** Upload your demo video and project files to the **Hackathon Submissions Drive folder** before **Dec 14, 2026 at 11:59 PM PT**. Create a subfolder named with **your name or project title**.
5. **Winners & Demo Slam:** After judging, winners will be announced and top projects will showcase what they built at a live **Demo Slam**.

---

## 3. Categories & Options (5 Prize Tracks)

| # | Category | Focus & Key Capabilities | Demo Required? |
| :-: | :--- | :--- | :-: |
| **1** | **AI Search** | Most creative search app on AlloyDB Express using vector, full-text, or hybrid search (`ScaNN`, `pgvector`, `BM25` / `RUM`, filtered search, or `ai.rank()`). | Yes |
| **2** | **AI Functions** | Most creative use of Gemini or Vertex AI directly inside SQL: `ai.if()`, `ai.rank()`, `ai.generate()`, `ai.classify()`, `ai.extract()`, `ai.analyze_sentiment()`, `ai.summarize()`, or `ai.forecast()`. **Bonus points for trying Smart Batching.** | Yes |
| **3** | **Direct Iceberg Access** | Most creative app reading Apache Iceberg tables straight from Cloud Storage in AlloyDB Express (e.g., joining lakehouse history with live app data using the Columnar Engine). | Yes |
| **4** | **Best Combo** | Best all-around app or agent combining **AI Search**, **AI Functions**, and **Direct Iceberg Access** together on AlloyDB Express. | Yes |
| **5** | **Best Friction Log** | Clearest, most helpful notes on bugs, rough edges, or confusing steps encountered with AlloyDB Express, MCP, AI features, or Iceberg. Open to all — can be submitted with or without a demo. | No |

---

## 4. Submission Requirements

**Core expectation:** Build something on AlloyDB Express and clearly explain **which AlloyDB features you used and why they mattered for your app**. Upload everything to a subfolder (your name or project title) inside the **Hackathon Submissions Drive folder** by **Dec 14, 2026 at 11:59 PM PT**.

### Deliverables Checklist

- [ ] **Working Demo (Video)** — **Required for Categories 1–4**
  - Short **3–5 minute video** showing your real app running on AlloyDB Express.
  - Walk through what the app does, show **live queries**, and explain **which AlloyDB features you used**.
- [ ] **Code Repo** — *Optional*
  - Link to your source code (e.g., GitHub repository).
- [ ] **Pitch Deck** — *Optional*
  - Quick **3–5 slide deck** explaining the problem, how it works, and why customers would care.
- [ ] **Friction Log** — *Optional (Required for Category 5)*
  - Document any bugs, confusing docs, or clunky steps hit along the way.
  - Include **steps to reproduce**, **screenshots or error messages**, and **what you wish worked better**.

---

## 5. AlloyDB Express Technical Specs & Setup Options

### Instance Specs, Free Tier & Auto-Pause
- **Engine & Compute:** PostgreSQL 18, **1–2 vCPUs**, up to **20 GB storage** (provisions in a few seconds).
- **Free Tier:** Every billing account gets **50 compute units** and **2 GB of storage** free per month for **12 months**.
- **Auto-Pause:** Automatically pauses when idle ($0 compute cost) and wakes back up in ~**20 seconds** on the next query.

### Provisioning Options (4 Ways)
1. **Cloud Console (Fastest):** Launches an Express cluster with Public DNS, Private Service Connect, and AlloyDB Studio ready right away.
   - Step 1: Open **AlloyDB** in the Google Cloud Console.
   - Step 2: Select the **AlloyDB Express** card.
   - Step 3: Choose a supported region.
   - Step 4: Click **Create cluster** and open **AlloyDB Studio**.
2. **AlloyDB Plugin:** Using the `alloydb-express` skill.
3. **Coding Agent (MCP):** Provision/manage via your coding agent using the Remote MCP Server.
4. **`gcloud` CLI:** Provision from the command line.

### Connection Options (4 Ways)
> **Note:** AlloyDB Express uses **Public DNS** or **Private Service Connect** instead of a static Public IP.

- **AlloyDB Studio** (in-console SQL editor)
- **AlloyDB Auth Proxy**
- **Language Connectors**
- **Authorized Network over Public DNS**

---

## 6. Feature Configuration Notes

### Enabling Direct Iceberg Access
1. **IAM Roles** (grant to your cluster's service account):
   - `roles/storage.objectViewer` on your GCS bucket
   - `roles/biglake.viewer` (if using Lakehouse runtime catalog)
2. **Database Flags** *(enabling restarts the instance)*:
   ```text
   google_columnar_engine.enabled=on
   google_columnar_engine.enable_iceberg_reads=on
   ```
3. **Express Limit:** Columnar engine memory is **fixed at 400 MB** on AlloyDB Express.

### Enabling AI Functions
1. Enable the `google_ml_integration` PostgreSQL extension.
2. Connect Vertex AI models following the **AI Functions Overview** guide.

---

## 7. Helpful Resources & Links

All links below are accessible directly from the [Participant Guide](https://serve-dot-zipline.googleplex.com/asset/861f9ad3-bd75-5e60-8c84-b05830e0e9a9/#links):

- **Event Links**
  - Registration Form
  - AlloyDB Express Hackathon Chat space
  - Hackathon Submissions Drive folder
- **Nov 12 Masterclass**
  - Session Recording
  - Masterclass Slides
- **AlloyDB Express**
  - Launch Blog
  - Express Overview
  - Create & Manage Clusters
  - Remote MCP Server Guide
  - AlloyDB Plugin (GitHub)
- **AlloyDB AI**
  - What is AlloyDB AI
  - ScaNN Vector Search
  - AI Functions Overview
  - Semantic Filtering & Operators
  - Reranking with `ai.rank`
  - `ai.classify` & `ai.extract` Blog
- **Direct Iceberg Access**
  - Access Apache Iceberg Data from AlloyDB

---

## 8. Organizing Team Contacts

Ask in the **Hackathon Chat space** or reach out to any organizer:

- **Shambhu Hegde** (`@shambhuhegde`)
- **Vinod kumar Subramanian** (`@vinks`)
- **Darshana Sivakumar** (`@darshanasivak`)
- **Paul Ramsey** (`@paulramsey`)
- **Nikhil Gaekwad** (`@nikhilga`)
- **Kumar Ramamurthy** (`@kramamurthy`)
