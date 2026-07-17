#!/usr/bin/env python3
from flask import Flask, render_template, request, jsonify, send_from_directory
import os
from datetime import datetime
from pathlib import Path
import traceback
import random
import sqlite3

def ensure_tables():
    conn = sqlite3.connect('wardrobe.db')
    c = conn.cursor()
    c.execute('CREATE TABLE IF NOT EXISTS clothes (id INTEGER PRIMARY KEY AUTOINCREMENT, filename TEXT NOT NULL, category TEXT, season TEXT, style TEXT, main_color TEXT, upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP)')
    c.execute('CREATE TABLE IF NOT EXISTS outfits (id INTEGER PRIMARY KEY AUTOINCREMENT, date DATE, clothes_ids TEXT, occasion TEXT, lucky_color TEXT)')
    conn.commit()
    conn.close()

def get_all_clothes():
    ensure_tables()
    conn = sqlite3.connect('wardrobe.db')
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute('SELECT * FROM clothes ORDER BY upload_date DESC')
    clothes = [dict(row) for row in c.fetchall()]
    conn.close()
    return clothes

def add_cloth(filename, category, season, style, main_color):
    ensure_tables()
    conn = sqlite3.connect('wardrobe.db')
    c = conn.cursor()
    c.execute('INSERT INTO clothes (filename, category, season, style, main_color) VALUES (?, ?, ?, ?, ?)', (filename, category, season, style, main_color))
    conn.commit()
    cloth_id = c.lastrowid
    conn.close()
    return cloth_id

def update_cloth(cloth_id, category, season, style, main_color):
    ensure_tables()
    conn = sqlite3.connect('wardrobe.db')
    c = conn.cursor()
    c.execute('UPDATE clothes SET category = ?, season = ?, style = ?, main_color = ? WHERE id = ?', (category, season, style, main_color, cloth_id))
    conn.commit()
    affected = c.rowcount
    conn.close()
    return affected > 0

def get_clothes_by_tags(category=None, season=None, style=None, color=None):
    ensure_tables()
    conn = sqlite3.connect('wardrobe.db')
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    query = 'SELECT * FROM clothes WHERE 1=1'
    params = []
    if category:
        query += ' AND category = ?'
        params.append(category)
    if season:
        query += ' AND season = ?'
        params.append(season)
    if style:
        query += ' AND style = ?'
        params.append(style)
    if color:
        query += ' AND main_color = ?'
        params.append(color)
    c.execute(query, params)
    clothes = [dict(row) for row in c.fetchall()]
    conn.close()
    return clothes

def classify_image(image_path):
    colors = ['紅色', '藍色', '綠色', '黃色', '黑色', '白色', '粉色', '紫色']
    return {'category': '上衣', 'season': '四季', 'style': '休閒', 'main_color': random.choice(colors)}

def recommend_ootd(occasion=None, requirements=None):
    all_clothes = get_all_clothes()
    if not all_clothes:
        return None, "衣櫃是空的！請先上傳衣服。"
    colors = ['紅色', '藍色', '綠色', '黃色', '黑色', '白色', '粉色', '紫色']
    lucky_color = random.choice(colors)
    tops = [c for c in all_clothes if c['category'] in ['上衣', '外套']]
    bottoms = [c for c in all_clothes if c['category'] in ['長褲', '短褲', '裙子']]
    if not tops or not bottoms:
        return None, "衣服類別不足"
    selected_top = random.choice([c for c in tops if c['main_color'] == lucky_color] or tops)
    selected_bottom = random.choice([c for c in bottoms if c['main_color'] == lucky_color] or bottoms)
    return {'items': [selected_top, selected_bottom], 'lucky_color': lucky_color, 'message': f'今日幸運色是 {lucky_color}！', 'occasion': occasion or '日常'}, None

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
UPLOAD_FOLDER = Path('static/uploads')
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

@app.route('/')
def index():
    try:
        clothes_count = len(get_all_clothes())
        total_size = sum(f.stat().st_size for f in UPLOAD_FOLDER.glob('*') if f.is_file())
        storage_info = {'used_mb': round(total_size / (1024 * 1024), 2), 'free_gb': 10, 'total_files': clothes_count}
        return render_template('index.html', clothes_count=clothes_count, storage_info=storage_info)
    except Exception as e:
        traceback.print_exc()
        return f"<h1>錯誤</h1><pre>{e}</pre>", 500

@app.route('/upload', methods=['GET', 'POST'])
def upload():
    if request.method == 'POST':
        from werkzeug.utils import secure_filename
        if 'file' not in request.files:
            return jsonify({'error': '沒有選擇檔案'}), 400
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': '沒有選擇檔案'}), 400
        if not ('.' in file.filename and file.filename.rsplit('.', 1)[1].lower() in {'png', 'jpg', 'jpeg', 'gif', 'webp'}):
            return jsonify({'error': '不支援的檔案格式'}), 400
        filename = secure_filename(file.filename)
        filename = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{filename}"
        file.save(str(UPLOAD_FOLDER / filename))
        classification = classify_image(str(UPLOAD_FOLDER / filename))
        cloth_id = add_cloth(filename, classification['category'], classification['season'], classification['style'], classification['main_color'])
        return jsonify({'success': True, 'cloth_id': cloth_id, 'classification': classification, 'filename': filename})
    return render_template('upload.html')

@app.route('/wardrobe')
def wardrobe():
    clothes = get_all_clothes()
    total_size = sum(f.stat().st_size for f in UPLOAD_FOLDER.glob('*') if f.is_file())
    return render_template('wardrobe.html', clothes=clothes, storage_info={'used_mb': round(total_size / (1024 * 1024), 2), 'free_gb': 10})

@app.route('/ootd', methods=['GET', 'POST'])
def ootd():
    if request.method == 'POST':
        data = request.get_json()
        outfit, error = recommend_ootd(data.get('occasion'), data.get('requirements'))
        if error:
            return jsonify({'error': error}), 400
        return jsonify(outfit)
    return render_template('ootd.html')

@app.route('/browse', methods=['GET', 'POST'])
def browse():
    if request.method == 'POST':
        data = request.get_json()
        clothes = get_clothes_by_tags(data.get('category'), data.get('season'), data.get('style'), data.get('color'))
        return jsonify(clothes)
    return render_template('browse.html')

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)

@app.route('/api/clothes/<int:cloth_id>', methods=['PUT', 'DELETE'])
def manage_cloth_api(cloth_id):
    try:
        if request.method == 'DELETE':
            print(f"DELETE request for cloth_id: {cloth_id}")
            
            conn = sqlite3.connect('wardrobe.db')
            conn.row_factory = sqlite3.Row
            c = conn.cursor()
            c.execute('SELECT filename FROM clothes WHERE id = ?', (cloth_id,))
            cloth = c.fetchone()
            
            if not cloth:
                conn.close()
                return jsonify({'success': False, 'error': '找不到該衣物'}), 404
            
            filename = cloth['filename']
            
            c.execute('DELETE FROM clothes WHERE id = ?', (cloth_id,))
            conn.commit()
            conn.close()
            
            try:
                file_path = UPLOAD_FOLDER / filename
                if file_path.exists():
                    file_path.unlink()
                    print(f"Deleted file: {filename}")
            except Exception as e:
                print(f"Failed to delete file: {e}")
            
            return jsonify({'success': True})
        
        elif request.method == 'PUT':
            print(f"UPDATE request for cloth_id: {cloth_id}")
            data = request.get_json()
            print(f"Received data: {data}")
            
            if not data:
                return jsonify({'success': False, 'error': '沒有收到資料'}), 400
            
            category = data.get('category')
            season = data.get('season')
            style = data.get('style')
            main_color = data.get('main_color')
            
            print(f"Updating: {category}, {season}, {style}, {main_color}")
            
            success = update_cloth(cloth_id, category, season, style, main_color)
            
            if success:
                print("Update successful")
                return jsonify({'success': True})
            else:
                print("Update failed - no rows affected")
                return jsonify({'success': False, 'error': '找不到該衣物'}), 404
            
    except Exception as e:
        print(f"Exception: {e}")
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
