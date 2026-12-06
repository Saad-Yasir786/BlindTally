# PostgreSQL setup (run once per laptop)

Open psql as the postgres superuser:

```
psql -U postgres
```

```sql
CREATE ROLE blindtally_app LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE;
\password blindtally_app
CREATE DATABASE blindtally OWNER blindtally_app;
\q
```

Put the password you typed into `backend/.env`:

```
DATABASE_URL=postgresql+psycopg2://blindtally_app:PASSWORD@127.0.0.1:5432/blindtally
```

If the password has special characters (@ : / # %) percent-encode them in the url.

## Check it only listens on localhost

```sql
SHOW listen_addresses;
```

Must show `localhost`. If not, set `listen_addresses = 'localhost'` in `postgresql.conf` and restart the service.

From the partner's laptop this must be refused:

```
Test-NetConnection <your-lan-ip> -Port 5432
```
