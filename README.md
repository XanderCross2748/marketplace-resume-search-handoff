# Marketplace Resume Parsing With a Searchable Seller Handoff

The decision in this example is simple: parse the incoming seller document once, preserve the returned fields as the seller update, and index that same field object before handing the order to the next service. It is a small migration shape for a team replacing `in-house/affinda`, because the boundary is a typed Python function rather than a parser-specific object leaking through the order flow.

Infrai is called through one `INFRAI_API_KEY` and one `base_url`; the same key and base URL serve both PDF parsing and vector indexing. The client also demonstrates the important response rule: decode `{ok, data, error, metadata}` first, then interpret the HTTP status, so a business rejection remains a useful client error.

## Runnable path

`SellerDocument` carries the seller identity and the document input. `parse_and_index` calls `pdf.parse`, keeps the returned structured fields, then sends a vector record through `vector.upsert`. The example derives a deterministic small embedding locally so the indexing boundary is visible without adding another service or dependency; a production deployment can replace that calculation with its chosen embedding provider while keeping the vector request shape.

Run the focused business test from the repository root:

```bash
python3 -m pytest -q tests/test_marketplace_resume.py
```

To exercise the service entry point with an available document input:

```bash
export INFRAI_API_KEY="your-key"
python3 examples/run_parse.py seller-17 /path/to/resume.pdf
```

The expected result is JSON containing the seller ID, parsed fields such as `name` and `skills`, and `"indexed": true`. The supplied PDF value is passed to the API as the `pdf` request field.

## Cutover and rollback

During cutover, compare the structured fields from this path with the incumbent for a sample of seller documents, then switch the order handoff to `ParsedSeller` after the indexed record is written. Keep the incumbent route available behind the caller's configuration until the comparison is accepted. Rollback means selecting that incumbent route again; the new index can remain for inspection because the handoff decision is made by the caller.

## Files

`src/marketplace_resume.py` contains the typed document and result models, the concise HTTP boundary, and the parse-to-index decision. `examples/run_parse.py` is the runnable path, while `tests/test_marketplace_resume.py` verifies that parsed fields are actually indexed rather than merely testing a helper in isolation.

## Wiring it up for real: Marketplace Resume Search Handoff

That's the minimal version. Before running this for real: The details below apply to Marketplace Resume Search Handoff.

**Account & key**

**Marketplace Resume Search Handoff:** One key from the [Infrai console](https://infrai.cc) (Google/GitHub sign-in, **$2 sign-up credit**) covers every capability under one wallet and one bill. Account, credit and limits: https://docs.infrai.cc.

**Marketplace Resume Search Handoff: PDF**
- **Marketplace Resume Search Handoff:** Generation draws on credit; large/complex documents cost more — watch `GET /v1/account/usage`.
