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