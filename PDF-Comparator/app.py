from flask import Flask, render_template, request
import hashlib
import os
import time

app = Flask(__name__)
app.secret_key = 'your_secret_key_here' 
UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def hash_file(filepath):
    h = hashlib.sha256()
    with open(filepath, 'rb') as file:
        for chunk in iter(lambda: file.read(65536), b''):
            h.update(chunk)
    return h.hexdigest()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/compare', methods=['POST'])
def compare_pdfs():
    try:
        # Check if both files are uploaded
        if 'pdf1' not in request.files or 'pdf2' not in request.files:
            return render_template('index.html', result='⚠ Please select both PDF files')

        pdf1 = request.files['pdf1']
        pdf2 = request.files['pdf2']

        # Validate filenames
        if pdf1.filename == '' or pdf2.filename == '':
            return render_template('index.html', result='⚠ Please select both PDF files')

        # Validate file extensions
        if not (pdf1.filename.lower().endswith('.pdf') and pdf2.filename.lower().endswith('.pdf')):
            return render_template('index.html', result='⚠ Please upload PDF files only')

        # Generate unique filenames using timestamp
        timestamp = str(int(time.time()))
        pdf1_path = os.path.join(UPLOAD_FOLDER, f"file1_{timestamp}.pdf")
        pdf2_path = os.path.join(UPLOAD_FOLDER, f"file2_{timestamp}.pdf")

        # Save the uploaded files
        pdf1.save(pdf1_path)
        pdf2.save(pdf2_path)

        # Generate hashes
        hash1 = hash_file(pdf1_path)
        hash2 = hash_file(pdf2_path)

        # Compare hashes
        result = "✅ IDENTICAL: The PDF files are exactly the same" if hash1 == hash2 else "❌ DIFFERENT: The PDF files are not identical"

        # Remove temporary files after comparison
        os.remove(pdf1_path)
        os.remove(pdf2_path)

        return render_template('index.html', result=result)

    except Exception as e:
        return render_template('index.html', result=f'⚠ ERROR: {str(e)}')

if __name__ == '__main__':
    app.run(debug=True)
