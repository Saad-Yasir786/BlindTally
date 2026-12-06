# Testing

Tests never touch `blindtally`, they use `blindtally_test` and exit if the name does not end in `_test`. Create it once as `postgres`:

```sql
CREATE DATABASE blindtally_test OWNER blindtally_app;
```

Run from `backend`:

```
pip install -r requirements-dev.txt
python -m pytest -q
```
