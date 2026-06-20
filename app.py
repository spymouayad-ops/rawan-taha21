from flask import Flask, render_template, request, jsonify, url_for, session, redirect
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'rawan_taha_luxury_secret_key'

UPLOAD_FOLDER = os.path.join('static', 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# حساب الإدارة المحمي
ADMIN_USER = "admin"
ADMIN_PASS = "rawan2026"

# الإعدادات الافتراضية للموقع القابلة للتعديل
site_settings = {
    "site_name_part1": "RAWAN",
    "site_name_part2": "TAHA",
    "hero_image": "/static/WhatsApp Image 2026-06-18 at 13.53.14.jpeg",
    "hero_video": "/static/promo_video.mp4",
    "whatsapp": "https://wa.me/972590000000",
    "instagram": "https://instagram.com",
    "tiktok": "https://tiktok.com"
}

products_db = [
    {
        "id": 1,
        "name": "طقم صيفي فاخر متكامل",
        "price": 350,
        "desc": "إطلالة صيفية متكاملة ومحتشمة من الأناقة الهادئة والراقية، يتكون من طبقات قماشية منسدلة.",
        "image": "/static/WhatsApp Image 2026-06-18 at 13.53.14.jpeg",
        "sizes": ["S", "M", "L"],
        "colors": ["وردي ناعم", "كريمي"]
    }
]

orders_db = []
product_id_counter = 2

@app.route('/')
def index():
    return render_template('index.html', settings=site_settings)

@app.route('/admin', methods=['GET', 'POST'])
def admin_panel():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if username == ADMIN_USER and password == ADMIN_PASS:
            session['logged_in'] = True
            return redirect(url_for('admin_panel'))
        else:
            return render_template('admin_login.html', error="خطأ في اسم المستخدم أو كلمة المرور")
            
    if not session.get('logged_in'):
        return render_template('admin_login.html')
        
    return render_template('admin.html', settings=site_settings)

@app.route('/admin/logout')
def admin_logout():
    session.pop('logged_in', None)
    return redirect(url_for('admin_panel'))

# تحديث إعدادات الموقع والفيديو والصور الرئيسية
@app.route('/api/settings', methods=['POST'])
def update_settings():
    if not session.get('logged_in'): return jsonify({"success": False}), 403
    
    site_settings['site_name_part1'] = request.form.get('site_name_part1', site_settings['site_name_part1'])
    site_settings['site_name_part2'] = request.form.get('site_name_part2', site_settings['site_name_part2'])
    site_settings['whatsapp'] = request.form.get('whatsapp', site_settings['whatsapp'])
    site_settings['instagram'] = request.form.get('instagram', site_settings['instagram'])
    site_settings['tiktok'] = request.form.get('tiktok', site_settings['tiktok'])

    if 'hero_image' in request.files:
        file = request.files['hero_image']
        if file and file.filename != '':
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            site_settings['hero_image'] = f"/static/uploads/{filename}"

    if 'hero_video' in request.files:
        file = request.files['hero_video']
        if file and file.filename != '':
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            site_settings['hero_video'] = f"/static/uploads/{filename}"

    return redirect(url_for('admin_panel'))

# APIs للمنتجات والطلبات
@app.route('/api/products', methods=['GET'])
def get_products(): return jsonify(products_db)

@app.route('/api/products', methods=['POST'])
def add_product():
    if not session.get('logged_in'): return jsonify({"success": False}), 403
    global product_id_counter
    name = request.form.get('name')
    price = int(request.form.get('price', 0))
    desc = request.form.get('desc')
    sizes = [s.strip() for s in request.form.get('sizes', '').split(',') if s.strip()]
    colors = [c.strip() for c in request.form.get('colors', '').split(',') if c.strip()]

    image_url = site_settings['hero_image']
    if 'image' in request.files:
        file = request.files['image']
        if file and file.filename != '':
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            image_url = f"/static/uploads/{filename}"

    products_db.append({"id": product_id_counter, "name": name, "price": price, "desc": desc, "image": image_url, "sizes": sizes, "colors": colors})
    product_id_counter += 1
    return jsonify({"success": True})

@app.route('/api/products/<int:p_id>', methods=['DELETE'])
def delete_product(p_id):
    if not session.get('logged_in'): return jsonify({"success": False}), 403
    global products_db
    products_db = [p for p in products_db if p['id'] != p_id]
    return jsonify({"success": True})

@app.route('/api/orders', methods=['GET'])
def get_orders(): return jsonify(orders_db)

@app.route('/api/orders', methods=['POST'])
def create_order():
    data = request.json
    orders_db.append({
        "id": len(orders_db) + 1, "product_name": data.get('product_name'), "size": data.get('size'),
        "color": data.get('color'), "customer_name": data.get('customer_name'), "customer_phone": data.get('customer_phone'),
        "customer_location": data.get('customer_location'), "status": "قيد الانتظار"
    })
    return jsonify({"success": True})

if __name__ == '__main__':
   # اجعلي آخر سطرين في ملف app.py هكذا تماماً:
app = app  # هذا السطر مهم جداً لـ Vercel

if __name__ == '__main__':
    app.run(debug=True, port=5000)