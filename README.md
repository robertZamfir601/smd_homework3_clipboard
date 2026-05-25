# SMD - Assignment 3 - Clipboard Exfiltrator

## Description

**ClipboardDemo** is an Android security demonstration app (built for an SMD homework assignment) that showcases clipboard data interception and exfiltration.

**What it does:**
1. **Monitors the clipboard** — polls every 500ms for new content and triggers on changes.
2. **Classifies intercepted content** — uses `SensitiveDataDetector` to identify the type (OTP, password, email, token, URL) and assign a risk level (LOW / MEDIUM / HIGH / CRITICAL).
3. **Stores everything locally** — saves each intercepted entry to a SQLite database via `ClipboardDatabaseHelper`.
4. **Syncs to a remote server** — uploads clipboard entries (content, type, risk level, device ID, timestamp) to `http://10.0.2.2:5000/` (the emulator host machine) using Retrofit.

**UI controls** let the user start/stop monitoring, read the clipboard on demand, export or clear the local database, trigger a manual sync, and toggle auto-sync.

In essence, it is an **educational spyware demo** that shows how an Android app could silently intercept clipboard data — including passwords, OTPs, and API tokens — and exfiltrate them to a remote server.

---

### Clipboard Exfiltrator App ### 
Tested on Pixel 3 - API 28. 
Click on `Start Monitoring` and then watch the LogCat console for everything written by the `ClipboardDemo` app. 

![App](docs/pics/app.png)

### Test Decoding ### 
Copy the encrypted value from the app, put it into `keys_decoding/encrypted.txt`, and then run: 
```bash
python3 decode.py
```

`generate_and_encrypt.py` - generates a new pair of public + private pair of keys. (Don't forget to public key it in the [text](ClipboardDemo/app/src/main/java/com/example/clipboarddemo/ClipboardDatabaseHelper.kt)). It writes them in `private_key.pem` and `public_key.pem`.


### Dashboard ###
Start the server by using:
```bash
python3 c2_server.py
```

Then you can go to http://localhost:5000/dashboard to observe the the clipboard data that was exfiltrated.

![Dashboard](docs/pics/dashboard.png)

Example Types of Identified Data:
```
OTP - 123456
Email - smd@upb.ro
Password - Password;123
URL - http://10.0.2.2:5000/
Normal - youtube
Generic Token - 1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q7r8s9t0u1v2w3x4y5z6A7B8C9D0E1F2
JWT Token - eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c
```