# AutoPassport

Verified vehicle maintenance log. Computer Networks Project 01, ITU Lahore.

## Run the backend (WSL)

```bash
sudo service postgresql start
cd backend
python3.12 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp ../.env.example ../.env   # then fill in real values
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## Socket programs

```bash
cd sockets
python3 server.py 0.0.0.0
python3 client.py <server IP>
```
