import rsa
from flask import Flask, jsonify, request

from cipher.ecc import ECCCipher
from cipher.rsa import RSACipher

app = Flask(__name__)
rsa_cipher = RSACipher()
ecc_cipher = ECCCipher()


@app.errorhandler(FileNotFoundError)
def missing_keys(error):
    return jsonify(error="Generate keys first."), 400


@app.errorhandler(ValueError)
@app.errorhandler(KeyError)
@app.errorhandler(OverflowError)
@app.errorhandler(rsa.DecryptionError)
def invalid_input(error):
    return jsonify(error="Invalid message, ciphertext or signature."), 400


@app.get("/api/rsa/generate_keys")
def rsa_generate_keys():
    rsa_cipher.generate_keys()
    return jsonify(message="Keys generated successfully")


@app.post("/api/rsa/encrypt")
def rsa_encrypt():
    data = request.json
    message = data["message"]
    key_type = data["key_type"]
    if key_type != "public":
        return jsonify(error="Encryption requires the public key."), 400
    _, key = rsa_cipher.load_keys()
    return jsonify(encrypted_message=rsa_cipher.encrypt(message, key).hex())


@app.post("/api/rsa/decrypt")
def rsa_decrypt():
    data = request.json
    ciphertext = data["ciphertext"]
    key_type = data["key_type"]
    if key_type != "private":
        return jsonify(error="Decryption requires the private key."), 400
    key, _ = rsa_cipher.load_keys()
    return jsonify(decrypted_message=rsa_cipher.decrypt(bytes.fromhex(ciphertext), key))


@app.post("/api/rsa/sign")
def rsa_sign_message():
    data = request.json
    message = data["message"]
    private_key, _ = rsa_cipher.load_keys()
    signature = rsa_cipher.sign(message, private_key)
    return jsonify(signature=signature.hex())


@app.post("/api/rsa/verify")
def rsa_verify_signature():
    data = request.json
    message = data["message"]
    signature_hex = data["signature"]
    _, public_key = rsa_cipher.load_keys()
    signature = bytes.fromhex(signature_hex)
    is_verified = rsa_cipher.verify(message, signature, public_key)
    return jsonify(is_verified=is_verified)


@app.get("/api/ecc/generate_keys")
def ecc_generate_keys():
    ecc_cipher.generate_keys()
    return jsonify(message="Keys generated successfully")


@app.post("/api/ecc/sign")
def ecc_sign_message():
    data = request.json
    message = data["message"]
    private_key, _ = ecc_cipher.load_keys()
    signature = ecc_cipher.sign(message, private_key)
    return jsonify(signature=signature.hex())


@app.post("/api/ecc/verify")
def ecc_verify_signature():
    data = request.json
    message = data["message"]
    signature_hex = data["signature"]
    _, public_key = ecc_cipher.load_keys()
    signature = bytes.fromhex(signature_hex)
    is_verified = ecc_cipher.verify(message, signature, public_key)
    return jsonify(is_verified=is_verified)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
