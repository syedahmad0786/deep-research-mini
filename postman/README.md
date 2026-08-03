# Postman

`openapi.json` is generated from FastAPI. The collection is converted from that contract and adds only the `agent_ops` replay, run chaining, and grounding assertions. The environment contains no secrets.

```powershell
postman-cli collection run postman/evidencegraph-research-engine.postman_collection.json -e postman/evidencegraph-research-engine.postman_environment.json --bail
```
