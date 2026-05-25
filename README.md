# smd_homework3_clipboard
SMD Homework 3 

### ClipboardDemo ### 
Tested on Pixel 3 - API 28. 
Click on `Start Monitoring` and then watch the LogCat console for everything written by the `ClipboardDemo` app. 

### Test Decoding ### 
Copy the encrypted value from the app, put it into `keys_decoding/encrypted.txt`, and then run: 
```bash
python3 decode.py
```


`generate_and_encrypt.py` - generates a new pair of public + private pair of keys. (Don't forget to public key it in the [text](ClipboardDemo/app/src/main/java/com/example/clipboarddemo/ClipboardDatabaseHelper.kt)). It writes them in `private_key.pem` and `public_key.pem`.



### Dashboard ###
```
python3 c2_server.py
```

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

![Dashboard](docs/pics/dashboard.png)