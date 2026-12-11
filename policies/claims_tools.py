import sqlite3
from pathlib import Path
from langchain_core.tools import tool

DB_PATH = Path(__file__).parent / "claims.db"



@tool 

def get_claim(claim_id: str) -> dict:
    """Get full details of ONE insurance claim by its claim ID (e.g. 'CLM-1002'),
    including the policy (product, dates, sum insured, deductible, status)
    and the customer (name, city).""" 
    conn = sqlite3.connect(f"{DB_PATH.as_uri()}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    row = conn.execute("""
        SELECT c.claim_id, c.claim_type, c.incident_date, c.claim_date,
               c.claimed_amount, c.status AS claim_status, c.description,
               p.policy_id, p.product, p.start_date, p.end_date,
               p.sum_insured, p.deductible, p.status AS policy_status,
               cu.customer_id, cu.name AS customer_name, cu.city
        FROM claims c
        JOIN policies p   ON c.policy_id = p.policy_id
        JOIN customers cu ON p.customer_id = cu.customer_id
        WHERE c.claim_id = ?
    """, (claim_id.strip().upper(),)).fetchone()
    conn.close()
    return dict(row) if row else {"error": f"Claim {claim_id} not found"}


@tool
def get_customer_claim_history(customer_id: str) -> dict:
    """Get ALL claims ever filed by a customer (e.g. 'CUST-004') across all their policies,
    with totals. Use this to check claim frequency and past rejections when
    assessing fraud risk. Find the customer_id first using get_claim if needed."""
    conn = sqlite3.connect(f"{DB_PATH.as_uri()}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("""
        SELECT c.claim_id, p.product, c.claim_type, c.incident_date,
               c.claimed_amount, c.status
        FROM claims c
        JOIN policies p ON c.policy_id = p.policy_id
        WHERE p.customer_id = ?
        ORDER BY c.incident_date
    """, (customer_id.strip().upper(),)).fetchall()
    conn.close()

    claims = [dict(r) for r in rows]
    return {
        "customer_id": customer_id.strip().upper(),
        "total_claims": len(claims),
        "total_claimed_inr": sum(c["claimed_amount"] for c in claims),
        "claims": claims,
    }
