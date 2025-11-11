from flask import Blueprint, render_template, request, send_file, redirect, url_for, flash, jsonify, session, send_from_directory, current_app
from thumbnail_creator.app.services import generate_thumbnail, generate_stability_image, send_to_n8n_webhook
from thumbnail_creator.app.utils import load_config, save_config
from thumbnail_creator.app.database import get_db
import os
import base64
import uuid

bp = Blueprint('routes', __name__)

@bp.route('/health')
def health():
    return "OK"

@bp.route('/')
def index():
    return render_template('index.html')

@bp.route('/generate', methods=['POST'])
def generate():
    title = request.form['title']
    background_image = request.files.get('background_image')

    uploads_dir = os.path.join(current_app.root_path, '../uploads')
    if not os.path.exists(uploads_dir):
        os.makedirs(uploads_dir)

    if background_image:
        filename = str(uuid.uuid4()) + os.path.splitext(background_image.filename)[1]
        background_image_path = os.path.join(uploads_dir, filename)
        background_image.save(background_image_path)
    else:
        config = load_config()
        if config.get('STABILITY_API_KEY'):
            prompt = f"Uma thumbnail para um vídeo do YouTube com o título: {title}"
            background_image_path = generate_stability_image(prompt)
            if not background_image_path:
                flash('Erro ao gerar imagem com a Stability AI. Usando imagem padrão.', 'danger')
                background_image_path = os.path.join(current_app.root_path, 'static/images/default_background.png')
        else:
            background_image_path = os.path.join(current_app.root_path, 'static/images/default_background.png')

    output_filename = str(uuid.uuid4()) + '.png'
    output_path = os.path.join(uploads_dir, output_filename)

    output_path = generate_thumbnail(title, background_image_path, output_path=output_path)
    session['generated_thumbnail_path'] = output_path

    if output_path:
        db = get_db()
        db.execute(
            'INSERT INTO history (title, background_image, thumbnail_path) VALUES (?, ?, ?)',
            (title, background_image_path, output_path)
        )
        db.commit()
        return send_file(output_path, mimetype='image/png')
    else:
        return "Erro ao gerar a thumbnail", 500

@bp.route('/settings', methods=['GET', 'POST'])
def settings():
    if request.method == 'POST':
        config = load_config()
        config['STABILITY_API_KEY'] = request.form['stability_api_key']
        config['N8N_WEBHOOK_URL'] = request.form['n8n_webhook_url']
        save_config(config)
        flash('Configurações salvas com sucesso!', 'success')
        return redirect(url_for('routes.settings'))

    config = load_config()
    return render_template('settings.html', config=config)

@bp.route('/get_thumbnail_base64', methods=['GET'])
def get_thumbnail_base64():
    path = session.get('generated_thumbnail_path')
    if path and os.path.exists(path):
        with open(path, "rb") as image_file:
            encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
        return jsonify({'thumbnail': encoded_string})
    return jsonify({'error': 'Thumbnail não encontrada'}), 404

@bp.route('/send_to_n8n', methods=['POST'])
def send_to_n8n():
    data = request.json
    if send_to_n8n_webhook(data):
        return jsonify({'status': 'success'})
    return jsonify({'status': 'error'}), 500

@bp.route('/history')
def history():
    db = get_db()
    thumbnails = db.execute(
        'SELECT id, title, thumbnail_path, created_at FROM history ORDER BY created_at DESC'
    ).fetchall()
    return render_template('history.html', thumbnails=thumbnails)

@bp.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(os.path.join(current_app.root_path, '../uploads'), filename)
