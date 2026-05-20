"""
Quick API test script.
Usage:  py test_api.py
Requires the backend to be running on http://localhost:8000
"""
import urllib.request
import urllib.parse
import urllib.error
import json
import time

BASE = "http://localhost:8000"
PASS = 0
FAIL = 0
ts   = str(int(time.time()))


def ok(msg):
    global PASS
    PASS += 1
    print(f"  [PASS]  {msg}")


def fail(msg):
    global FAIL
    FAIL += 1
    print(f"  [FAIL]  {msg}")


def post(path, data, headers=None, form=False):
    url = BASE + path
    if form:
        body = urllib.parse.urlencode(data).encode()
        ct   = "application/x-www-form-urlencoded"
    else:
        body = json.dumps(data).encode()
        ct   = "application/json"
    req = urllib.request.Request(url, data=body, method="POST")
    req.add_header("Content-Type", ct)
    if headers:
        for k, v in headers.items():
            req.add_header(k, v)
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def get(path, headers=None):
    url = BASE + path
    req = urllib.request.Request(url)
    if headers:
        for k, v in headers.items():
            req.add_header(k, v)
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def upload(path, filename, content, headers):
    boundary = f"----boundary{ts}"
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'
        f"Content-Type: text/plain\r\n\r\n"
        f"{content}\r\n"
        f"--{boundary}--"
    ).encode()
    url = BASE + path
    req = urllib.request.Request(url, data=body, method="POST")
    req.add_header("Content-Type", f"multipart/form-data; boundary={boundary}")
    for k, v in headers.items():
        req.add_header(k, v)
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def download(path, headers):
    url = BASE + path
    req = urllib.request.Request(url)
    for k, v in headers.items():
        req.add_header(k, v)
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()


# ──────────────────────────────────────────────────────────────
print()
print("  ==========================================")
print("    SECURE FILE SHARING — API TESTS")
print("  ==========================================")

# ── 1. Health check ───────────────────────────────────────────
print("\n  [ Health ]")
s, d = get("/")
if s == 200:  ok(f"Backend online  ->  {d['message']}")
else:          fail(f"Backend offline (HTTP {s})")

# ── 2. Register ───────────────────────────────────────────────
print("\n  [ Register ]")
u1, p1 = f"alice_{ts}", "AlicePass1"
u2, p2 = f"bob_{ts}",   "BobPass2"

s, d = post("/auth/register", {"username": u1, "password": p1})
if s == 200 and d.get("username") == u1:  ok(f"Registered '{u1}'  (id={d['id']})")
else:                                      fail(f"Register alice failed: {d}")

s, d = post("/auth/register", {"username": u2, "password": p2})
if s == 200 and d.get("username") == u2:  ok(f"Registered '{u2}'  (id={d['id']})")
else:                                      fail(f"Register bob failed: {d}")

s, d = post("/auth/register", {"username": u1, "password": p1})
if s == 400:  ok("Duplicate username rejected (400)")
else:          fail(f"Duplicate should be rejected, got {s}")

# ── 3. Login ──────────────────────────────────────────────────
print("\n  [ Login ]")
s, d = post("/auth/login", {"username": u1, "password": p1}, form=True)
if s == 200 and d.get("access_token"):
    tok1 = d["access_token"]
    ok(f"'{u1}' login OK  ->  JWT issued")
else:
    fail(f"alice login failed: {d}")
    tok1 = ""

s, d = post("/auth/login", {"username": u2, "password": p2}, form=True)
if s == 200 and d.get("access_token"):
    tok2 = d["access_token"]
    ok(f"'{u2}' login OK  ->  JWT issued")
else:
    fail(f"bob login failed: {d}")
    tok2 = ""

s, d = post("/auth/login", {"username": u1, "password": "WRONG"}, form=True)
if s == 401:  ok("Wrong password rejected (401)")
else:          fail(f"Wrong password should be 401, got {s}")

h1 = {"Authorization": f"Bearer {tok1}"}
h2 = {"Authorization": f"Bearer {tok2}"}

# ── 4. Auth/me ────────────────────────────────────────────────
print("\n  [ Auth/me ]")
s, d = get("/auth/me", h1)
if s == 200 and d.get("username") == u1:  ok(f"/auth/me returns correct user  ({d['username']})")
else:                                      fail(f"/auth/me failed: {d}")

s, d = get("/auth/me")
if s == 401:  ok("No token  ->  401 Unauthorized")
else:          fail(f"Should be 401, got {s}")

s, d = get("/auth/me", {"Authorization": "Bearer fake.token.here"})
if s == 401:  ok("Fake token  ->  401 Unauthorized")
else:          fail(f"Fake token should be 401, got {s}")

# ── 5. Upload ─────────────────────────────────────────────────
print("\n  [ Upload ]")
s, f1 = upload("/files/upload", "report.txt",  "Q3 revenue: up 15 percent.", h1)
if s == 200 and f1.get("id"):  ok(f"Uploaded 'report.txt'   (id={f1['id']}, {f1['size']}B)")
else:                           fail(f"Upload 1 failed: {f1}")

s, f2 = upload("/files/upload", "secret.txt",  "Top secret data here.",     h1)
if s == 200 and f2.get("id"):  ok(f"Uploaded 'secret.txt'   (id={f2['id']}, {f2['size']}B)")
else:                           fail(f"Upload 2 failed: {f2}")

s, f3 = upload("/files/upload", "bob_note.txt", "Bob private note.",         h2)
if s == 200 and f3.get("id"):  ok(f"Uploaded 'bob_note.txt' (id={f3['id']}, {f3['size']}B)")
else:                           fail(f"Upload 3 failed: {f3}")

# ── 6. List ───────────────────────────────────────────────────
print("\n  [ List Files ]")
s, d = get("/files/", h1)
if s == 200 and len(d) == 2:  ok(f"Alice sees {len(d)} own files")
else:                          fail(f"Alice list wrong: {len(d)} files")

s, d = get("/files/", h2)
if s == 200 and len(d) == 1:  ok(f"Bob sees {len(d)} own file")
else:                          fail(f"Bob list wrong: {len(d)} files")

# ── 7. Download & Decrypt ─────────────────────────────────────
print("\n  [ Download + Decrypt ]")
s, content = download(f"/files/download/{f1['id']}", h1)
if s == 200 and content == "Q3 revenue: up 15 percent.":
    ok(f"report.txt decrypted correctly")
else:
    fail(f"report.txt mismatch: '{content}'")

s, content = download(f"/files/download/{f2['id']}", h1)
if s == 200 and content == "Top secret data here.":
    ok(f"secret.txt decrypted correctly")
else:
    fail(f"secret.txt mismatch: '{content}'")

# ── 8. Share ──────────────────────────────────────────────────
print("\n  [ Share ]")
s, d = post(f"/files/share/{f1['id']}", {"username": u2, "permission_level": "read"}, h1)
if s == 200:  ok(f"Shared report.txt with '{u2}'")
else:          fail(f"Share failed: {d}")

s, d = post(f"/files/share/{f1['id']}", {"username": u2, "permission_level": "read"}, h1)
if s == 400:  ok("Duplicate share rejected (400)")
else:          fail(f"Duplicate share should be 400, got {s}")

s, d = post(f"/files/share/{f1['id']}", {"username": "nonexistent_xyz", "permission_level": "read"}, h1)
if s == 404:  ok("Share with unknown user rejected (404)")
else:          fail(f"Unknown user share should be 404, got {s}")

# ── 9. Shared Files ───────────────────────────────────────────
print("\n  [ Shared With Me ]")
s, d = get("/files/shared", h2)
if s == 200 and len(d) == 1 and d[0]["original_name"] == "report.txt":
    ok(f"Bob sees shared file: '{d[0]['original_name']}'")
else:
    fail(f"Bob shared list wrong: {d}")

s, content = download(f"/files/download/{f1['id']}", h2)
if s == 200 and content == "Q3 revenue: up 15 percent.":
    ok("Bob decrypted alice's shared file correctly")
else:
    fail(f"Bob shared download mismatch: '{content}'")

s, _ = download(f"/files/download/{f2['id']}", h2)
if s == 403:  ok("Bob blocked from alice's unshared file (403)")
else:          fail(f"Should be 403, got {s}")

# ── 10. Admin ─────────────────────────────────────────────────
print("\n  [ Admin Account ]")
s, d = post("/auth/login", {"username": "admin", "password": "admin"}, form=True)
if s == 200:
    ta = d["access_token"]
    s2, d2 = get("/auth/me", {"Authorization": f"Bearer {ta}"})
    if d2.get("role") == "admin":  ok("Admin login OK  (role=admin)")
    else:                           fail(f"Admin role wrong: {d2}")
else:
    fail(f"Admin login failed: {d}")

# ── Summary ───────────────────────────────────────────────────
print()
print("  ==========================================")
print(f"   PASSED : {PASS}")
print(f"   FAILED : {FAIL}")
print(f"   TOTAL  : {PASS + FAIL}")
print("  ==========================================")
print()

