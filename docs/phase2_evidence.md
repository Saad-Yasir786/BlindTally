# Phase 2 evidence

Every screenshot must show the hostname in the prompt. Replace `13` if your subnet differs.

## Addressing

On each VM:

```
ip link
ip -br addr
ip route
```

Fill the table with the MAC of the host-only adapter (`ip link`).

| Hostname | Lab IP / mask | Gateway | MAC | Role |
|---|---|---|---|---|
| bsai25013-web | 192.168.13.10/24 | none (on-link) | 08:00:27:c4:10:f6 | VM1: Nginx + frontend |
| bsai25013-api | 192.168.13.20/24 | none (on-link) | 08:00:27:ab:15:10 | VM2: backend + PostgreSQL |

## Connectivity

VM1:

```
ip addr
ip route
ip neigh
ping -c 3 192.168.13.20
```

VM2:

```
ip addr
ip route
ip neigh
ping -c 3 192.168.13.10
```

## Name resolution

VM1:

```
cat /etc/hosts
ping -c 3 api.lab.local
```

## Services

VM1 and VM2:

```
sudo ss -tulnp
```

VM2 must show the backend on `192.168.13.20:8000` and PostgreSQL on `127.0.0.1:5432`. VM1 shows Nginx on `:80`.

## Integration

Browser on the host at `http://192.168.13.10`: register, sign in as admin, approve the student, create an election, vote as the student, close it, results. Screenshot the login, the form and the records list.

Host:

```
curl http://192.168.13.10/api/v1/health
```

`hostname` must be VM2's and `database` must be `true`.

## Client IP through the proxy

Host:

```
curl http://192.168.13.10/api/v1/whoami
```

VM2:

```
sudo journalctl -u blindtally -n 10 --no-pager
```

The log line shows `192.168.13.10 x-real-ip=192.168.13.1 GET /api/v1/whoami 200`.

## Reboot test

```
sudo reboot
```

On VM2 after it boots:

```
systemctl is-active postgresql blindtally
curl http://192.168.13.10/api/v1/health
```

## Answers

Q1. The network address is 192.168.13.0, the broadcast address is 192.168.13.255 and there are 254 usable hosts, 192.168.13.1 to 192.168.13.254, VM1 ANDs the destination IP with its mask, if the result is its own network it sends directly on the link (it finds the MAC with ARP), if not it sends the packet to the default gateway, here both VMs are in the same /24 so it always sends directly, and the host-only adapter has no gateway

Q2. Linux follows the order in /etc/nsswitch.conf on the hosts line, files first, which is /etc/hosts, then dns, that is why api.lab.local resolves from /etc/hosts without any DNS server, with a DNS server the name could be looked up there too, so it would not need to be added by hand on every machine, but /etc/hosts would still win because it comes first

Q3. 127.0.0.1 means only programs on the same machine can connect, 0.0.0.0 means every network interface, so every adapter of the machine, a specific IP means only that one interface, the backend listens on 192.168.13.20 so only the lab network can reach it and not the NAT adapter, PostgreSQL listens on 127.0.0.1 so only the backend on the same VM can reach it

Q4. Nginx opens its own TCP connection to VM2, so the source IP of that connection is VM1's IP 192.168.13.10, the browser's connection ends at Nginx, the real client IP is passed in the X-Real-IP header (and X-Forwarded-For), and the backend only trusts that header when the connection comes from VM1

Q5. The browser only talks to VM1 so the backend and the database are never exposed to clients, VM2 has one entry point to protect, the internal addresses stay hidden, everything is one origin so no CORS is needed and the cookie works, and Nginx can add TLS, rate limits and firewall rules in front later
