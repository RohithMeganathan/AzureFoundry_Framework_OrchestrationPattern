# Concurrent Business Analysis Orchestration

Python solution using **Microsoft Agent Framework** [Concurrent Orchestration](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/concurrent) with **Azure AI Foundry** deployed models.

## Architecture

```mermaid
flowchart LR
    Request[Business Request] --> Dispatcher[ConcurrentBuilder Dispatcher]
    Dispatcher --> Sales[SalesAnalysisAgent]
    Dispatcher --> Customer[CustomerAnalysisAgent]
    Dispatcher --> Revenue[RevenueAnalysisAgent]
    Sales --> Aggregator[Executive Report Aggregator]
    Customer --> Aggregator
    Revenue --> Aggregator
    Aggregator --> Report[Executive Business Report]
```

| Component | Responsibility |
|-----------|----------------|
| `SalesAnalysisAgent` | Sales trends, top products, growth/decline |
| `CustomerAnalysisAgent` | Acquisition, retention/churn, segments |
| `RevenueAnalysisAgent` | Revenue growth, profitability, financial risks |
| `BusinessAnalysisManager` | `ConcurrentBuilder` workflow, custom aggregator, executive report |

## Setup

1. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Azure AI Foundry**

   - Deploy a chat model in your project (note the **deployment name**).
   - Copy `.env.example` to `.env` (endpoints, model name, paths — **no API keys**).
   - Create `D:\Agent\secrets.txt` (or copy `secrets/secrets.txt.example`) with `FOUNDRY_API_KEY` and endpoints.
   - Set `SECRETS_FILE_PATH` in `.env` (default: `D:/Agent/secrets.txt`).

3. **Authenticate**

   **Option A — API key** (stored in secrets file only):

   ```text
   # secrets/secrets.txt
   FOUNDRY_API_KEY=your-key
   ```

   `.env` must include `AZURE_OPENAI_ENDPOINT=https://....openai.azure.com/openai/v1`.

   **Option B — Azure CLI:** omit `FOUNDRY_API_KEY` in the secrets file and run `az login`.

4. **Run**

   **Interactive (recommended)** — type or paste your business data when prompted:

   ```bash
   python main.py
   ```

   Press **Enter twice** on a blank line when you are done pasting.

   Other options:

   ```bash
   python main.py --sample              # built-in Northwind demo data
   python main.py --file my_data.txt    # read request from a file
   python main.py --stream              # interactive + live specialist output
   python main.py -h                    # help
   ```

## Grounding agents with real data (one source per agent)

| Agent | Data option | Tool | `.env` setting |
|-------|-------------|------|----------------|
| **SalesAnalysisAgent** | File | `read_business_data_file` | `DATA_FILE_PATH` |
| **CustomerAnalysisAgent** | SQL | `run_sql_query` | `BUSINESS_SQLITE_PATH` |
| **RevenueAnalysisAgent** | API | `fetch_business_api` | `BUSINESS_API_BASE_URL` |

Each agent gets **only its own tool** — not all three.

**Setup all three (recommended for demo):**

```env
DATA_FILE_PATH=data/sample_business_metrics.json
BUSINESS_SQLITE_PATH=data/business.db
BUSINESS_API_BASE_URL=https://your-api.example.com
```

```powershell
python scripts/seed_sample_database.py
python main.py
```

Example prompt:

```text
Sales: load from the data file. Customer: query customer_metrics in SQL.
Revenue: call the API at /metrics/revenue. Then analyze for leadership.
```

The **manager** does not use tools — it merges the three specialist reports.

For production SQL Server / PostgreSQL, extend `run_sql_query` in `tools/business_data_tools.py` with your driver.

## Project layout

```
agents/           # Specialist agent definitions + Foundry client helper
tools/            # Function tools (file, SQL, API)
data/             # Sample metrics file + SQLite DB (after seed script)
config/           # Environment-based settings
manager/          # BusinessAnalysisManager (ConcurrentBuilder + aggregation)
main.py           # Workflow execution entry point
.env.example      # Template for Foundry + data source configuration
```

## References

- [Concurrent orchestration (Python)](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/concurrent?pivots=programming-language-python)
- [Microsoft Foundry provider](https://learn.microsoft.com/en-us/agent-framework/agents/providers/microsoft-foundry)
- [agent-framework on GitHub](https://github.com/microsoft/agent-framework)
