# Phase 2 deployment

Subnet 192.168.13.0/24. VM1 is 192.168.13.10 (web), VM2 is 192.168.13.20 (api). Replace `enp0s3`/`enp0s8` in the netplan files if `ip link` shows other names.

## VM1: Nginx + frontend

```
sudo hostnamectl set-hostname bsai25013-web
sudo cp deploy/netplan/vm1.yaml /etc/netplan/60-lab.yaml
sudo chmod 600 /etc/netplan/60-lab.yaml
sudo netplan apply
cat deploy/hosts-vm1.txt | sudo tee -a /etc/hosts
sudo apt install -y nginx
sudo mkdir -p /var/www/app
```

From the laptop after `npm run build`:

```
scp -r frontend/dist <user>@192.168.13.10:/tmp/
```

On VM1:

```
sudo cp -r /tmp/dist/* /var/www/app/
sudo cp deploy/nginx/lab /etc/nginx/sites-available/lab
sudo ln -sf /etc/nginx/sites-available/lab /etc/nginx/sites-enabled/lab
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t && sudo systemctl reload nginx
sudo systemctl enable nginx
```

## VM2: backend + PostgreSQL

```
sudo hostnamectl set-hostname bsai25013-api
sudo cp deploy/netplan/vm2.yaml /etc/netplan/60-lab.yaml
sudo chmod 600 /etc/netplan/60-lab.yaml
sudo netplan apply
sudo apt install -y postgresql python3-venv
```

In `postgresql.conf` set `listen_addresses = 'localhost'` and `password_encryption = scram-sha-256`. In `pg_hba.conf` add the line from `deploy/pg_hba-line.txt` above the other host rules. Create the role and database as in `docs/postgres_setup.md`, then `sudo systemctl restart postgresql`.

```
sudo useradd -r -s /usr/sbin/nologin blindtally
sudo mkdir -p /opt/blindtally && sudo cp -r backend deploy /opt/blindtally/
cd /opt/blindtally/backend
sudo python3 -m venv .venv
sudo .venv/bin/pip install -r requirements.txt
sudo cp ../deploy/vm2.env.example .env
```

Edit `.env`: generate the four keys with `.venv/bin/python -m scripts.gen_secrets`, set the database password and `ADMIN_EMAIL`/`ADMIN_PASSWORD`.

```
sudo chown -R blindtally: /opt/blindtally
sudo chmod 600 /opt/blindtally/backend/.env
sudo -u blindtally .venv/bin/python -m scripts.init_db
sudo -u blindtally .venv/bin/python -m scripts.seed_admin
sudo cp ../deploy/systemd/blindtally.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now postgresql blindtally
```

Remove `ADMIN_PASSWORD` from `.env` after seeding.

## Checks

```
sudo ss -tulnp
curl http://192.168.13.10/api/v1/health
curl http://192.168.13.10/api/v1/whoami
sudo journalctl -u blindtally -n 20
```

Reboot both VMs once and repeat.
