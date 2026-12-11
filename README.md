# Insurance Claims Copilot

An agentic AI assistant that reviews insurance claims. A LangGraph agent chains SQL lookups (claim, policy, customer history) with RAG over policy wording, runs six fraud/eligibility red-flag checks, and recommends **Approve / Reject / Investigate** with cited policy clauses. It is a recommendation only; a human handler makes the final decision.

## How it works
1. `get_claim` fetches the claim, policy and customer details.
2. `get_customer_claim_history` fetches the customer's past claims.
3. `search_policy` retrieves the relevant policy clauses for the claim's product (Home, Motor or Health).
4. The agent reports the red flags, the coverage with clause citations, and a recommendation.

**Red-flag checks:** incident outside policy dates, lapsed policy, incident within 30 days of policy start, claim of 80% or more of sum insured, more than 30 days between incident and claim, and 3 or more claims in 12 months.

## Tech stack
Python, LangGraph, LangChain, Groq LLM, Hugging Face embeddings (`all-MiniLM-L6-v2`), SQLite

## Design notes
- **RAG:** policy markdown is split by headers (policy name, section), tagged with a `product` metadata field, and retrieved with a metadata filter.
- **SQL safety:** the database is opened read-only and queries are parameterised.
- **Tools** are modular and reusable (`claims_tools.py`, `policy_rag.py`).
- Data is synthetic.

## Project structure
| File | Purpose |
|---|---|
| `01_setup.ipynb` | Groq LLM setup and test call |
| `02_database.ipynb` | Claims database |
| `03_tools.ipynb` | SQL tools for the agent |
| `04_rag.ipynb` | Policy loading, chunking, embeddings, retrieval |
| `05_agent.ipynb` | LangGraph agent and example claim review |
| `claims_tools.py` | SQL tools (module) |
| `policy_rag.py` | Policy search tool (module) |
| `claims.db` | Synthetic claims database |
| `policies/` | Home, Motor and Health policy documents |

## Setup
```bash
pip install -r requirements.txt
cp .env.example .env   # add your GROQ_API_KEY and GROQ_MODEL
```
Then run the notebooks in order, ending with `05_agent.ipynb`.

## Status
Portfolio project, not a production system.
