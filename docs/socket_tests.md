# Socket tests

Server listens on TCP port 9000. It replies `LOCAL` when the client ip is 127.0.0.1 or the server's own ip, otherwise `REMOTE`.

```
python sockets\server.py <bind_ip> [server_ip]
python sockets\client.py <server_ip> [message] [hold_seconds]
```

`hold_seconds` keeps the connection open after the reply so it can be captured with netstat.

## Setup

Find the ip of each laptop with `ipconfig` (IPv4 Address of the Wi-Fi adapter). Both laptops must be on the same Wi-Fi.

Allow the port through Windows Firewall on the laptop running the server (cmd as Administrator), and remove the rule after testing:

```
netsh advfirewall firewall add rule name="BlindTally 9000" dir=in action=allow protocol=TCP localport=9000
netsh advfirewall firewall delete rule name="BlindTally 9000"
```

## Tests

| # | Server (laptop A) | Client | Expected | Actual |
|---|---|---|---|---|
| 1 | `server.py 127.0.0.1` | A: `client.py 127.0.0.1` | LOCAL | |
| 2 | `server.py 127.0.0.1` | B: `client.py <A ip>` | Connection refused | |
| 3 | `server.py 0.0.0.0` | A: `client.py <A ip>` | LOCAL | |
| 4 | `server.py 0.0.0.0` | B: `client.py <A ip>` | REMOTE | |

Test 2 is refused because the server only accepts connections arriving on the loopback address. Test 3 gives LOCAL because the client's ip is the server's own ip.

## Evidence to capture

- Server window output for each test.
- Client window output for each test.
- Connection while a client is connected (run the client with a hold time, then in another window):

```
python sockets\client.py <A ip> hello 30
netstat -ano | findstr :9000
```

- Listening state for the bind address (shows 127.0.0.1:9000 or 0.0.0.0:9000):

```
netstat -an | findstr :9000
```
