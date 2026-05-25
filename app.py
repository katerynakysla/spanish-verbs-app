from flask import Flask, render_template, request, session, redirect, url_for
import sqlite3
import random
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps

app = Flask(__name__)
app.secret_key = 'super_secret_key_for_session'

# --- 1. ГЛОБАЛЬНІ НАЛАШТУВАННЯ ТА КОНСТАНТИ ---
ENDINGS = {
    'ar': {'yo': 'o', 'tú': 'as', 'él/ella/usted': 'a', 'nosotros/nosotras': 'amos', 'vosotros/vosotras': 'áis', 'ellos/ellas/ustedes': 'an'},
    'er': {'yo': 'o', 'tú': 'es', 'él/ella/usted': 'e', 'nosotros/nosotras': 'emos', 'vosotros/vosotras': 'éis', 'ellos/ellas/ustedes': 'en'},
    'ir': {'yo': 'o', 'tú': 'es', 'él/ella/usted': 'e', 'nosotros/nosotras': 'imos', 'vosotros/vosotras': 'ís', 'ellos/ellas/ustedes': 'en'}
}

PRONOUN_TO_COLUMN = {
    'yo': 'form_yo', 'tú': 'form_tu', 'él/ella/usted': 'form_el',
    'nosotros/nosotras': 'form_nosotros', 'vosotros/vosotras': 'form_vosotros',
    'ellos/ellas/ustedes': 'form_ellos'
}

# Алгоритм інтервалів: рівень -> дні до наступного показу
INTERVAL_MAP = {0: 0, 1: 1, 2: 3, 3: 7, 4: 14, 5: 30}

def get_db_connection():
    conn = sqlite3.connect('spanish.db')
    conn.row_factory = sqlite3.Row
    return conn

# --- 2. ЗАХИСТ СТОРІНОК ---
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# --- 3. АВТОРИЗАЦІЯ ---

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        hashed_pw = generate_password_hash(password)
        
        conn = get_db_connection()
        try:
            conn.execute('INSERT INTO Users (username, password_hash) VALUES (?, ?)', (username, hashed_pw))
            conn.commit()
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            return "Користувач з таким ім'ям вже існує!"
        finally:
            conn.close()
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM Users WHERE username = ?', (username,)).fetchone()
        conn.close()
        
        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            return redirect(url_for('index'))
        return "Неправильний логін або пароль"
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# --- 4. ГОЛОВНА СТОРІНКА ---

@app.route('/')
@login_required
def index():
    user_id = session['user_id']
    conn = get_db_connection()
    # Беремо дієслова та підтягуємо рівень прогресу для конкретного користувача
    query = '''
        SELECT v.*, IFNULL(up.level, 0) as level 
        FROM Verbs v
        LEFT JOIN UserProgress up ON v.id = up.verb_id AND up.user_id = ?
    '''
    verbs = conn.execute(query, (user_id,)).fetchall()
    conn.close()
    return render_template('index.html', verbs=verbs)

# --- 5. ТРЕНАЖЕР ---

@app.route('/practice', methods=['GET', 'POST'])
@login_required
def practice():
    user_id = session['user_id']
    conn = get_db_connection()
    now = datetime.now()
    
    if request.method == 'GET':
        # 1. Фіксуємо вибраний модуль (щоб при переході до наступного слова тип не губився)
        v_type = request.args.get('type')
        if v_type:
            session['current_module_type'] = v_type
        else:
            v_type = session.get('current_module_type', 'all') # 'all' - це резервний варіант для всіх типів

        # 2. Базовий запит: шукаємо слова, час повторення яких настав або вони ще нові
        base_query = ''' 
            SELECT v.*, IFNULL(up.level, 0) as level
            FROM Verbs v
            LEFT JOIN UserProgress up ON v.id = up.verb_id AND up.user_id = ?
            WHERE (up.next_review <= ? OR up.next_review IS NULL)
        '''
        
        # 3. ЖОРСТКА ІЗОЛЯЦІЯ МОДУЛІВ
        if v_type in ['1', '2', '3']:
            query = base_query + ' AND v.verb_type_id = ? ORDER BY RANDOM() LIMIT 1'
            verb = conn.execute(query, (user_id, now, v_type)).fetchone()
        else:
            # Для режиму "Всі типи" (або 'all') шукаємо по всій базі
            query = base_query + ' ORDER BY RANDOM() LIMIT 1'
            verb = conn.execute(query, (user_id, now)).fetchone()

        # 4. КОНТРОЛЬ КІНЦЯ МОДУЛЯ
        # Якщо дієслів немає, значить на сьогодні всі слова вибраного модуля вивчені!
        if not verb:
            conn.close()
            return render_template('module_complete.html', v_type=v_type)

        pronoun = random.choice(list(PRONOUN_TO_COLUMN.keys()))
        
        # Зберігаємо дані в сесії для перевірки відповіді (POST)
        session['test_verb_id'] = verb['id']
        session['test_verb_infinitive'] = verb['infinitive']
        session['test_verb_type'] = verb['verb_type_id']
        session['test_verb_level'] = verb['level']
        session['test_pronoun'] = pronoun
        
        conn.close()
        return render_template('practice.html', verb=verb, pronoun=pronoun, v_type=v_type)

    # --- POST-запит (Користувач надіслав відповідь) ---
    user_answer = request.form.get('answer', '').lower().strip()
    verb_id = session.get('test_verb_id')
    verb_type_id = session.get('test_verb_type')
    current_level = session.get('test_verb_level', 0)
    infinitive = session.get('test_verb_infinitive')
    pronoun = session.get('test_pronoun')
    
    # Визначаємо правильну відповідь
    correct_answer = ""
    if verb_type_id in [2, 3]:
        column_name = PRONOUN_TO_COLUMN[pronoun]
        result = conn.execute(f"SELECT {column_name} FROM IrregularConjugations WHERE verb_id = ?", (verb_id,)).fetchone()
        if result: correct_answer = result[0]
    
    if not correct_answer:
        suffix = infinitive[-2:]
        stem = infinitive[:-2]
        correct_answer = stem + ENDINGS[suffix][pronoun]

    is_correct = (user_answer == correct_answer)

    # Розрахунок інтервалу SRS
    new_level = min(current_level + 1, 5) if is_correct else 0
    days_to_add = INTERVAL_MAP[new_level]
    new_review_date = (datetime.now() + timedelta(days=days_to_add)).strftime('%Y-%m-%d %H:%M:%S')

    # Оновлення прогресу для користувача
    conn.execute('''
        INSERT OR REPLACE INTO UserProgress (user_id, verb_id, level, next_review)
        VALUES (?, ?, ?, ?)
    ''', (user_id, verb_id, new_level, new_review_date))
    conn.commit()

    # Нарахування балів (стрік)
    if 'score' not in session: session['score'] = 0
    session['score'] = session['score'] + 1 if is_correct else 0

    conn.close()
    return render_template('result.html', 
                           is_correct=is_correct, 
                           user_answer=user_answer, 
                           correct_answer=correct_answer, 
                           verb_name=infinitive, 
                           pronoun_name=pronoun,
                           current_score=session['score'],
                           next_level=new_level)

# --- 6. СТОРІНКА СТАТИСТИКИ ---

@app.route('/stats')
@login_required
def stats():
    user_id = session['user_id']
    conn = get_db_connection()
    
    # Збираємо дані
    total_verbs = conn.execute('SELECT COUNT(*) FROM Verbs').fetchone()[0]
    started_verbs = conn.execute('SELECT COUNT(*) FROM UserProgress WHERE user_id = ?', (user_id,)).fetchone()[0]
    learned_verbs = conn.execute('SELECT COUNT(*) FROM UserProgress WHERE user_id = ? AND level = 5', (user_id,)).fetchone()[0]
    
    # Розподіл по рівнях
    levels_dist = conn.execute('''
        SELECT level, COUNT(*) as count 
        FROM UserProgress 
        WHERE user_id = ? 
        GROUP BY level
    ''', (user_id,)).fetchall()
    
    conn.close()
    
    percent = round((started_verbs / total_verbs) * 100) if total_verbs > 0 else 0
    
    return render_template('stats.html', 
                           total=total_verbs, 
                           started=started_verbs, 
                           learned=learned_verbs, 
                           dist=levels_dist,
                           percent=percent)

# --- ЗАПУСК ДОДАТКА ---
if __name__ == '__main__':
    app.run(debug=True, port=5002)