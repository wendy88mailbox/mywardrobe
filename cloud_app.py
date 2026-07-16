#!/usr/bin/env python3
"""雲端部署版本 - 簡化版（不需要 Pillow）"""

from flask import Flask, render_template, request, jsonify, send_from_directory
import os
from datetime import datetime
from pathlib import Path
import traceback
import random

# 資料庫
import sqlite3

def init_db():
    """初始化資料庫"""
    conn = sqlite3.connect('wardrobe.db')
    c = conn.cursor()
    
    c.execute('''
        CREATE TABLE IF NOT EXISTS clothes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            category TEXT,
            season TEXT,
            style TEXT,
            main_color TEXT,
            upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    c.execute('''
        CREATE TABLE IF NOT EXISTS outfits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date DATE,
            clothes_ids TEXT,
            occasion TEXT,
            lucky_color TEXT
        )
    ''')
    
    conn.commit()
    conn.close()

def get_all_clothes():
    """取得所有衣物"""
    conn = sqlite3.connect('wardrobe.db')
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute('SELECT * FROM clothes ORDER BY upload_date DESC')
    clothes = [dict(row) for row in c.fetchall()]
    conn.close()
    return clothes

def add_cloth(filename, category, season, style, main_color):
    """新增衣物"""
    conn = sqlite3.connect('wardrobe.db')
    c = conn.cursor()
    c.execute('''
        INSERT INTO clothes (filename, category, season, style, main_color)
        VALUES (?, ?, ?, ?, ?)
    ''', (filename, category, season, style, main_color))
    conn.commit()
    cloth_id = c.lastrowid
    conn.close()
    return cloth_id

def get_clothes_by_tags(category=None, season=None, style=None, color=None):
    """根據標籤篩選衣物"""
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

# 簡化的 AI 分類（不需要圖片處理）
def classify_image(image_path):
    """簡單的預設分類"""
    colors = ['紅色', '藍色', '綠色', '黃色', '黑色', '白色', '粉色', '紫色', '棕色', '灰色']
    
    return {
        'category': '上衣',
        'season': '四季',
        'style': '休閒',
        'main_color': random.choice(colors)
    }

# OOTD 推薦
def recommend_ootd(occasion=None, requirements=None):
    """推薦 OOTD"""
    all_clothes = get_all_clothes()
    if not all_clothes:
        return None, "衣櫃是空的！請先上傳衣服。"
    
    # 幸運色
    colors = ['紅色', '藍色', '綠色', '黃色', '黑色', '白色', '粉色', '紫色']
    lucky_color = random.choice(colors)
    
    # 配對上衣 + 下身
    tops = [c for c in all_clothes if c['category'] in ['上衣', '外套']]
    bottoms = [c for c in all_clothes if c['category'] in ['長褲', '短褲', '裙子']]
    
    if not tops or not bottoms:
        return None, "衣服類別不足，無法配對"
    
    # 優先選幸運色
    lucky_tops = [c for c in tops if c['main_color'] == lucky_color]
    lucky_bottoms = [c for c in bottoms if c['main_color'] == lucky_color]
    
    selected_top = random.choice(lucky_tops if lucky_tops else tops)
    selected_bottom = random.choice(lucky_bottoms if lucky_bottoms else bottoms)
    
    return {
        'items': [selected_top, selected_bottom],
        'lucky_color': lucky_color,
        'message': f'今日幸運色是 {lucky_color}！',
        'occasion': occasion or '日常'
    }, None

# Flask App
app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

# 上傳資料夾
UPLOAD_FOLDER = Path('static/uploads')
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

@app.route('/')
def index():
    try:
        clothes_count = len(get_all_clothes())
        
        # 計算儲存空間
        total_size = sum(f.stat().st_size for f in UPLOAD_FOLDER.glob('*') if f.is_file())
        used_mb = total_size / (1024 * 1024)
        
        storage_info = {
            'used_mb': round(used_mb, 2),
            'free_gb': 10,
            'total_files': clothes_count
        }
        
        return render_template('index.html', 
                              clothes_count=clothes_count,
                              storage_info=storage_info)
    except Exception as e:
        print(f"錯誤: {e}")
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
        
        allowed = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
        if not ('.' in file.filename and file.filename.rsplit('.', 1)[1].lower() in allowed):
            return jsonify({'error': '不支援的檔案格式'}), 400
        
        # 儲存檔案（不壓縮）
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{timestamp}_{filename}"
        filepath = UPLOAD_FOLDER / filename
        file.save(str(filepath))
        
        # 簡單分類
        classification = classify_image(str(filepath))
        
        # 存資料庫
        cloth_id = add_cloth(
            filename=filename,
            category=classification['category'],
            season=classification['season'],
            style=classification['style'],
            main_color=classification['main_color']
        )
        
        return jsonify({
            'success': True,
            'cloth_id': cloth_id,
            'classification': classification,
            'filename': filename
        })
    
    return render_template('upload.html')

@app.route('/wardrobe')
def wardrobe():
    clothes = get_all_clothes()
    total_size = sum(f.stat().st_size for f in UPLOAD_FOLDER.glob('*') if f.is_file())
    storage_info = {
        'used_mb': round(total_size / (1024 * 1024), 2),
        'free_gb': 10
    }
    return render_template('wardrobe.html', clothes=clothes, storage_info=storage_info)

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
        clothes = get_clothes_by_tags(
            data.get('category'),
            data.get('season'),
            data.get('style'),
            data.get('color')
        )
        return jsonify(clothes)
    return render_template('browse.html')

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)

if __name__ == '__main__':
    init_db()
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
