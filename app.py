import os
import sqlite3
import json
from datetime import datetime
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify

basedir = os.path.abspath(os.path.dirname(__file__))
app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'kvartira_secret_key_2026_prod')

DATABASE = os.path.join(basedir, 'kvartira.db')


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        phone TEXT,
        password TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS houses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        address TEXT NOT NULL,
        city TEXT NOT NULL,
        district TEXT,
        price REAL NOT NULL,
        rooms INTEGER NOT NULL,
        area REAL NOT NULL,
        floor INTEGER DEFAULT 1,
        total_floors INTEGER DEFAULT 1,
        type TEXT DEFAULT 'sotish',
        status TEXT DEFAULT 'yangi',
        description TEXT,
        features TEXT,
        images TEXT,
        phone TEXT,
        owner TEXT,
        user_id INTEGER,
        date_added DATE DEFAULT CURRENT_DATE,
        FOREIGN KEY (user_id) REFERENCES users(id)
    )''')

    c.execute("SELECT COUNT(*) FROM houses")
    if c.fetchone()[0] == 0:
        houses = [
            ("Shahar markazidagi zamonaviy kvartira", "Toshkent, Amir Temur ko'chasi 15", "Toshkent", "Shayxontohur", 85000, 3, 95, 5, 9, "sotish", "yangi", "Shahar markazida joylashgan, yangidan ta'mirlangan zamonaviy kvartira. Barcha qulayliklar mavjud.", "Balkon,Lift,Parkovka,Konditsioner,Internet", "https://images.unsplash.com/photo-1502672260266-1c1ef2d93688?w=800", "+998901234567", "Alisher Karimov", 1),
            ("Oilaviy uy - Olmazor tumanida", "Toshkent, Olmazor ko'chasi 42", "Toshkent", "Olmazor", 62000, 2, 68, 3, 5, "sotish", "foydalanilgan", "Olmazor tumanida joylashgan, shinam kvartira. Maktab va bog'chaga yaqin.", "Balkon,Internet,Mebel", "https://images.unsplash.com/photo-1522708323590-d24dbb6b0267?w=800", "+998912345678", "Nodir Raximov", 2),
            ("Luksg kvartira - Tinchlik ko'chasi", "Toshkent, Tinchlik ko'chasi 8", "Toshkent", "Yakkasaroy", 120000, 4, 130, 7, 12, "sotish", "yangi", "Premium klass kvartira. Panoramik derazalar, smart uy tizimi.", "Balkon,Lift,Parkovka,Konditsioner,Internet,Mebel,Smart uy", "https://images.unsplash.com/photo-1600596542815-ffad4c1539a9?w=800", "+998933456789", "Sardor Mirzayev", 3),
            ("Ijara uchun shinam kvartira", "Samarqand, Registon ko'chasi 12", "Samarqand", "Markaz", 450, 2, 55, 2, 3, "ijara", "foydalanilgan", "Samarqand shahri markazida, Registonga yaqin. Ijara uchun qulay.", "Internet,Mebel,Konditsioner", "https://images.unsplash.com/photo-1493809842364-78817add7ffb?w=800", "+998944567890", "Jamshid Alimov", 4),
            ("Yangi qurilish - Buxoro", "Buxoro, Al-Buxoriy ko'chasi 25", "Buxoro", "Al-Buxoriy", 45000, 3, 82, 4, 5, "sotish", "qurilayotgan", "Yangi qurilayotgan uyda kvartira. Sotuvdan oldin bron qilish mumkin.", "Lift,Parkovka,Balkon", "https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?w=800", "+998955678901", "Baxtiyor Nazarov", 5),
            ("Hovlida uy - Qarshi", "Qarshi, Navoiy ko'chasi 18", "Qarshi", "Navoiy", 35000, 4, 150, 1, 1, "sotish", "foydalanilgan", "Qarshi shahrida hovlida uy. Katta hovli, garaj, issiqxona.", "Garaj,Hovli,Issiqxona,Suv", "https://images.unsplash.com/photo-1568605114967-8130f3a36994?w=800", "+998976789012", "Otabek Shodiyev", 6),
            ("Zamonaviy loyiha - Namangan", "Namangan, Bobur ko'chasi 7", "Namangan", "Bobur", 52000, 3, 78, 4, 5, "sotish", "yangi", "Namangan shahrida yangi qurilgan zamonaviy uy. Metro yaqin.", "Lift,Internet,Konditsioner", "https://images.unsplash.com/photo-1560448204-e02f11c3d0e2?w=800", "+998987654321", "Dilshod Karimov", 1),
            ("Ijara - Andijon markazi", "Andijon, Mustaqillik ko'chasi 20", "Andijon", "Markaz", 380, 2, 50, 1, 2, "ijara", "foydalanilgan", "Andijon markazida ijara uchun kvartira. Hamma narsa mavjud.", "Mebel,Internet", "https://images.unsplash.com/photo-1560185007-5f0bb1866cab?w=800", "+998991234567", "Jasur Toshmatov", 2),
        ]
        c.executemany('''INSERT INTO houses (title, address, city, district, price, rooms, area, floor, total_floors, type, status, description, features, images, phone, owner, user_id)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''', houses)

        users = [
            ("Alisher Karimov", "alisher@mail.com", "+998901234567", "123456"),
            ("Nodir Raximov", "nodir@mail.com", "+998912345678", "123456"),
        ]
        c.executemany('INSERT INTO users (name, email, phone, password) VALUES (?,?,?,?)', users)

    conn.commit()
    conn.close()


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Iltimos, tizimga kiring!', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


@app.route('/')
def index():
    conn = get_db()
    houses = conn.execute('SELECT * FROM houses ORDER BY date_added DESC LIMIT 6').fetchall()
    total_houses = conn.execute('SELECT COUNT(*) FROM houses').fetchone()[0]
    total_users = conn.execute('SELECT COUNT(*) FROM users').fetchone()[0]
    cities = conn.execute('SELECT DISTINCT city FROM houses').fetchall()
    conn.close()
    return render_template('index.html', houses=houses, total_houses=total_houses, total_users=total_users, cities=cities)


@app.route('/houses')
def houses_list():
    conn = get_db()
    search = request.args.get('search', '')
    city = request.args.get('city', '')
    house_type = request.args.get('type', '')
    rooms = request.args.get('rooms', '')
    min_price = request.args.get('min_price', '')
    max_price = request.args.get('max_price', '')
    min_area = request.args.get('min_area', '')
    max_area = request.args.get('max_area', '')

    query = 'SELECT * FROM houses WHERE 1=1'
    params = []

    if search:
        query += ' AND (title LIKE ? OR address LIKE ? OR city LIKE ?)'
        params.extend([f'%{search}%', f'%{search}%', f'%{search}%'])
    if city:
        query += ' AND city = ?'
        params.append(city)
    if house_type:
        query += ' AND type = ?'
        params.append(house_type)
    if rooms:
        query += ' AND rooms = ?'
        params.append(int(rooms))
    if min_price:
        query += ' AND price >= ?'
        params.append(float(min_price))
    if max_price:
        query += ' AND price <= ?'
        params.append(float(max_price))
    if min_area:
        query += ' AND area >= ?'
        params.append(float(min_area))
    if max_area:
        query += ' AND area <= ?'
        params.append(float(max_area))

    query += ' ORDER BY date_added DESC'
    houses = conn.execute(query, params).fetchall()
    all_cities = conn.execute('SELECT DISTINCT city FROM houses').fetchall()
    conn.close()
    return render_template('houses.html', houses=houses, cities=all_cities, search=search, city=city, house_type=house_type, rooms=rooms, min_price=min_price, max_price=max_price, min_area=min_area, max_area=max_area)


@app.route('/house/<int:id>')
def house_detail(id):
    conn = get_db()
    house = conn.execute('SELECT * FROM houses WHERE id = ?', (id,)).fetchone()
    conn.close()
    if not house:
        flash('Uy topilmadi!', 'error')
        return redirect(url_for('houses_list'))
    return render_template('house_detail.html', house=house)


@app.route('/add-house', methods=['GET', 'POST'])
@login_required
def add_house():
    if request.method == 'POST':
        title = request.form['title']
        address = request.form['address']
        city = request.form['city']
        district = request.form.get('district', '')
        price = float(request.form['price'])
        rooms = int(request.form['rooms'])
        area = float(request.form['area'])
        floor = int(request.form.get('floor', 1))
        total_floors = int(request.form.get('total_floors', 1))
        house_type = request.form.get('type', 'sotish')
        status = request.form.get('status', 'yangi')
        description = request.form.get('description', '')
        features = ','.join(request.form.getlist('features'))
        images = request.form.get('images', 'https://images.unsplash.com/photo-1502672260266-1c1ef2d93688?w=800')
        phone = request.form.get('phone', '')
        owner = request.form.get('owner', session.get('user_name', ''))

        conn = get_db()
        conn.execute('''INSERT INTO houses (title, address, city, district, price, rooms, area, floor, total_floors, type, status, description, features, images, phone, owner, user_id)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
            (title, address, city, district, price, rooms, area, floor, total_floors, house_type, status, description, features, images, phone, owner, session['user_id']))
        conn.commit()
        conn.close()
        flash('E\'lon muvaffaqiyatli qo\'shildi!', 'success')
        return redirect(url_for('houses_list'))

    return render_template('add_house.html')


@app.route('/edit-house/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_house(id):
    conn = get_db()
    house = conn.execute('SELECT * FROM houses WHERE id = ?', (id,)).fetchone()
    if not house:
        conn.close()
        flash('Uy topilmadi!', 'error')
        return redirect(url_for('houses_list'))
    if house['user_id'] != session['user_id']:
        conn.close()
        flash('Sizda bu e\'lonni tahrirlash huquqi yo\'q!', 'error')
        return redirect(url_for('house_detail', id=id))

    if request.method == 'POST':
        conn.execute('''UPDATE houses SET title=?, address=?, city=?, district=?, price=?, rooms=?, area=?, floor=?, total_floors=?, type=?, status=?, description=?, features=?, images=?, phone=?, owner=? WHERE id=?''',
            (request.form['title'], request.form['address'], request.form['city'], request.form.get('district', ''),
             float(request.form['price']), int(request.form['rooms']), float(request.form['area']),
             int(request.form.get('floor', 1)), int(request.form.get('total_floors', 1)),
             request.form.get('type', 'sotish'), request.form.get('status', 'yangi'),
             request.form.get('description', ''), ','.join(request.form.getlist('features')),
             request.form.get('images', ''), request.form.get('phone', ''), request.form.get('owner', ''), id))
        conn.commit()
        conn.close()
        flash('E\'lon yangilandi!', 'success')
        return redirect(url_for('house_detail', id=id))

    conn.close()
    return render_template('edit_house.html', house=house)


@app.route('/delete-house/<int:id>')
@login_required
def delete_house(id):
    conn = get_db()
    house = conn.execute('SELECT * FROM houses WHERE id = ?', (id,)).fetchone()
    if house and house['user_id'] == session['user_id']:
        conn.execute('DELETE FROM houses WHERE id = ?', (id,))
        conn.commit()
        flash('E\'lon o\'chirildi!', 'success')
    conn.close()
    return redirect(url_for('houses_list'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone = request.form.get('phone', '')
        password = request.form['password']

        conn = get_db()
        existing = conn.execute('SELECT id FROM users WHERE email = ?', (email,)).fetchone()
        if existing:
            conn.close()
            flash('Bu email allaqachon ro\'yxatdan o\'tgan!', 'error')
            return redirect(url_for('register'))

        conn.execute('INSERT INTO users (name, email, phone, password) VALUES (?, ?, ?, ?)', (name, email, phone, password))
        conn.commit()
        user = conn.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
        conn.close()

        session['user_id'] = user['id']
        session['user_name'] = user['name']
        session['user_email'] = user['email']
        flash('Muvaffaqiyatli ro\'yxatdan o\'tdingiz!', 'success')
        return redirect(url_for('index'))
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        conn = get_db()
        user = conn.execute('SELECT * FROM users WHERE email = ? AND password = ?', (email, password)).fetchone()
        conn.close()

        if user:
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            session['user_email'] = user['email']
            flash(f'Xush kelibsiz, {user["name"]}!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Email yoki parol noto\'g\'ri!', 'error')
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    flash('Tizimdan chiqdingiz.', 'info')
    return redirect(url_for('index'))


@app.route('/profile')
@login_required
def profile():
    conn = get_db()
    user = conn.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    my_houses = conn.execute('SELECT * FROM houses WHERE user_id = ? ORDER BY date_added DESC', (session['user_id'],)).fetchall()
    conn.close()
    return render_template('profile.html', user=user, my_houses=my_houses)


@app.route('/api/search')
def api_search():
    conn = get_db()
    q = request.args.get('q', '')
    houses = conn.execute('SELECT * FROM houses WHERE title LIKE ? OR address LIKE ? OR city LIKE ? LIMIT 10',
        (f'%{q}%', f'%{q}%', f'%{q}%')).fetchall()
    conn.close()
    return jsonify([dict(h) for h in houses])


if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)
else:
    init_db()
