import json, subprocess, sys
import os
WAREHOUSE = "d8487cbf315446a4"
PROFILE = ["--profile", os.environ["DATABRICKS_PROFILE"]] if os.environ.get("DATABRICKS_PROFILE") else []
def sql(q):
    body = {"warehouse_id": WAREHOUSE, "statement": q, "wait_timeout": "50s", "format": "JSON_ARRAY", "disposition": "INLINE"}
    out = subprocess.run(["databricks", *PROFILE, "api", "post", "/api/2.0/sql/statements", "--json", json.dumps(body)], capture_output=True, text=True, shell=False)
    if out.returncode: raise SystemExit(out.stderr)
    r = json.loads(out.stdout)
    st = r["status"]["state"]
    while st in ("PENDING", "RUNNING"):
        o = subprocess.run(["databricks", *PROFILE, "api", "get", f"/api/2.0/sql/statements/{r['statement_id']}"], capture_output=True, text=True)
        r = json.loads(o.stdout); st = r["status"]["state"]
    if st != "SUCCEEDED": raise SystemExit(json.dumps(r["status"]))
    cols = [c["name"] for c in r["manifest"]["schema"]["columns"]]
    rows = r.get("result", {}).get("data_array", []) or []
    chunks = r["manifest"].get("total_chunk_count", 1)
    for i in range(1, chunks):
        o = subprocess.run(["databricks", *PROFILE, "api", "get", f"/api/2.0/sql/statements/{r['statement_id']}/result/chunks/{i}"], capture_output=True, text=True)
        rows += json.loads(o.stdout).get("data_array", [])
    return cols, rows
if __name__ == "__main__":
    for q in sys.argv[1:]:
        c, rows = sql(q); print(q[:80]); print(c); [print(r) for r in rows[:12]]; print(len(rows), "rows\n")
