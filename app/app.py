from flask import Flask, request, render_template, send_file
from PIL import Image, ImageEnhance, ImageFilter
import os

app = Flask(__name__)

UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # Limit max upload size to 16MB

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def apply_filter(image_path, filter_type, enhance_value=1.0):
    image = Image.open(image_path)

    if filter_type == 'grayscale':
        image = image.convert('L')
    elif filter_type == 'brightness':
        enhancer = ImageEnhance.Brightness(image)
        image = enhancer.enhance(enhance_value)
    elif filter_type == 'contrast':
        enhancer = ImageEnhance.Contrast(image)
        image = enhancer.enhance(enhance_value)
    elif filter_type == 'saturation':
        enhancer = ImageEnhance.Color(image)
        image = enhancer.enhance(enhance_value)
    elif filter_type == 'gamma':
        gamma_table = [int((x / 255) ** enhance_value * 255) for x in range(256)]
        image = image.point(gamma_table * len(image.getbands()))
    elif filter_type == 'blur':
        image = image.filter(ImageFilter.GaussianBlur(radius=enhance_value))
    # Additional filters
    elif filter_type == 'sharpen':
        enhancer = ImageEnhance.Sharpness(image)
        image = enhancer.enhance(enhance_value)
    elif filter_type == 'edge_enhance':
        image = image.filter(ImageFilter.EDGE_ENHANCE)
    elif filter_type == 'emboss':
        image = image.filter(ImageFilter.EMBOSS)
    elif filter_type == 'contour':
        image = image.filter(ImageFilter.CONTOUR)
    elif filter_type == 'detail':
        image = image.filter(ImageFilter.DETAIL)

    return image

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return 'No file part'

    file = request.files['file']

    if file.filename == '':
        return 'No selected file'

    if file and allowed_file(file.filename):
        filename = file.filename
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        return render_template('filter.html', filename=filename)
    else:
        return 'File type not allowed'

@app.route('/apply_filter', methods=['POST']) 
def apply_image_filter():
    filter_type = request.form['filter'] 
    filename = request.form['filename']
    enhance_value = float(request.form.get('enhance_value', 1.0))
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)

    filtered_image = apply_filter(file_path, filter_type, enhance_value)

    filtered_image_path = 'filtered_' + filename
    filtered_image.save(os.path.join(app.config['UPLOAD_FOLDER'], filtered_image_path))

    return send_file(os.path.join(app.config['UPLOAD_FOLDER'], filtered_image_path), as_attachment=True)

if __name__ == '__main__':  
    app.run(debug=True)    