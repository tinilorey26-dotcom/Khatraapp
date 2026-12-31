
import os
from flask import Flask, request, jsonify, abort
from PIL import Image
import pytesseract
from googletrans import Translator

app = Flask(__name__)
translator = Translator()

upload_folder = "secure_storage"
os.makedirs(upload_folder, exist_ok=True)

AUTHORIZED_KEYS = {
    "phone_device_1": "secret_key_1",
    "phone_device_2": "secret_key_2"
}

def verify_access():
    token = request.headers.get("X-API-Key")
    if token not in AUTHORIZED_KEYS.values():
        abort(403)

database = [] 
@app.route('/')
def home():
    return "App is running!"
    
@app.route('/upload', methods=['POST'])
def upload_file():
    verify_access()
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    
    file = request.files['file']
    filepath = os.path.join(upload_folder, file.filename)
    file.save(filepath)

    # Nepali OCR
    text = pytesseract.image_to_string(Image.open(filepath), lang='nep')

    record = {
        "filename": file.filename,
        "path": filepath,
        "ocr_text": text
    }
    database.append(record)
    return jsonify({"message": "File processed and saved successfully"}), 201

@app.route('/search', methods=['GET'])
def search_name():
    verify_access()
    query = request.args.get('query', '')
    
    # अंग्रेजी क्वेरीलाई नेपालीमा अनुवाद गर्ने
    translated_query = translator.translate(query, dest='nep').text
    
    results = []
    for record in database:
        if translated_query in record['ocr_text'] or query in record['ocr_text']:
            results.append({
                "filename": record['filename'],
                "ocr_text": record['ocr_text']
            })

    return jsonify({"results": results})

if __name__ == '__main__':
    app.run(port=5000)
