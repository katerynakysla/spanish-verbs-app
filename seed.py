import sqlite3

def seed_database():
    conn = sqlite3.connect('spanish.db')
    cursor = conn.cursor()

    # 1. Очищення старих даних (видаляємо таблиці, щоб почати з чистого аркуша)
    cursor.execute('DROP TABLE IF EXISTS IrregularConjugations')
    cursor.execute('DROP TABLE IF EXISTS UserProgress')
    cursor.execute('DROP TABLE IF EXISTS Verbs')
    cursor.execute('DROP TABLE IF EXISTS Users')

    # 2. Створення таблиць
    cursor.execute('CREATE TABLE Users (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE, password_hash TEXT)')
    
    cursor.execute('CREATE TABLE Verbs (id INTEGER PRIMARY KEY AUTOINCREMENT, infinitive TEXT, translation_uk TEXT, verb_type_id INTEGER)')
    
    cursor.execute('''CREATE TABLE UserProgress (
        user_id INTEGER, verb_id INTEGER, level INTEGER DEFAULT 0, 
        next_review DATETIME DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (user_id, verb_id))''')
    
    cursor.execute('''CREATE TABLE IrregularConjugations (
        id INTEGER PRIMARY KEY AUTOINCREMENT, verb_id INTEGER,
        form_yo TEXT, form_tu TEXT, form_el TEXT, form_nosotros TEXT, form_vosotros TEXT, form_ellos TEXT)''')

    # 3. Дані дієслів
    verbs_data = [
        # 1 - правильні
        ('adivinar', 'здогадуватися', 1, None), ('afeitar', 'голити', 1, None), ('alquilar', 'орендувати', 1, None),
        ('andar', 'ходити', 1, None), ('aprender', 'вивчати', 1, None), ('bailar', 'танцювати', 1, None),
        ('bajar', 'спускатися', 1, None), ('bañar', 'купати', 1, None), ('beber', 'пити', 1, None),
        ('buscar', 'шукати', 1, None), ('cambiar', 'міняти', 1, None), ('cantar', 'співати', 1, None),
        ('casar', 'одружувати', 1, None), ('cenar', 'вечеряти', 1, None), ('cepillar', 'чистити', 1, None),
        ('cocinar', 'готувати', 1, None), ('comer', 'їсти', 1, None), ('cometer', 'вчиняти', 1, None),
        ('completar', 'завершувати', 1, None), ('comprar', 'купувати', 1, None), ('comprender', 'розуміти', 1, None),
        ('contestar', 'відповідати', 1, None), ('correr', 'бігати', 1, None), ('creer', 'вірити', 1, None),
        ('dedicar', 'присвячувати', 1, None), ('dejar', 'залишати', 1, None), ('desayunar', 'снідати', 1, None),
        ('dibujar', 'малювати', 1, None), ('divorciar', 'розлучати', 1, None), ('duchar', 'мити під душем', 1, None),
        ('enviar', 'надсилати', 1, None), ('escribir', 'писати', 1, None), ('escuchar', 'слухати', 1, None),
        ('esquiar', 'кататися на лижах', 1, None), ('estudiar', 'вивчатися', 1, None), ('ganar', 'вигравати', 1, None),
        ('hablar', 'говорити', 1, None), ('invitar', 'запрошувати', 1, None), ('lavar', 'мити', 1, None),
        ('leer', 'читати', 1, None), ('levantar', 'піднімати', 1, None), ('limpiar', 'чистити', 1, None),
        ('llamar', 'телефонувати', 1, None), ('llevar', 'нести', 1, None), ('mandar', 'надсилати', 1, None),
        ('memorizar', 'запам\'ятовувати', 1, None), ('mirar', 'дивитися', 1, None), ('montar', 'їздити', 1, None),
        ('nadar', 'плавати', 1, None), ('navegar', 'пливти під вітрилом', 1, None), ('odiar', 'ненавидіти', 1, None),
        ('pagar', 'платити', 1, None), ('pasear', 'прогулюватися', 1, None), ('peinar', 'розчесувати', 1, None),
        ('pesar', 'важити', 1, None), ('pintar', 'фарбувати', 1, None), ('practicar', 'практикуватися', 1, None),
        ('preguntar', 'запитувати', 1, None), ('preparar', 'готувати', 1, None), ('prestar', 'позичати', 1, None),
        ('pronunciar', 'вимовляти', 1, None), ('quemar', 'палити', 1, None), ('quitar', 'знімати', 1, None),
        ('recibir', 'отримувати', 1, None), ('regalar', 'дарувати', 1, None), ('regresar', 'повертатися', 1, None),
        ('reparar', 'ремонтувати', 1, None), ('responder', 'відповідати', 1, None), ('romper', 'ламати', 1, None),
        ('sacar', 'виймати', 1, None), ('saltar', 'стрибати', 1, None), ('saludar', 'вітатися', 1, None),
        ('tardar', 'запізнюватися', 1, None), ('terminar', 'закінчувати', 1, None), ('tocar', 'торкатися', 1, None),
        ('tomar', 'брати', 1, None), ('usar', 'використовувати', 1, None), ('vender', 'продавати', 1, None),
        ('viajar', 'подорожувати', 1, None), ('visitar', 'відвідувати', 1, None),

        # 2.1 - e -> ie
        ('sentir', 'відчувати', 2, 'e_ie'), ('sentar', 'сидіти', 2, 'e_ie'), ('querer', 'хотіти', 2, 'e_ie'),
        ('preferir', 'віддавати перевагу', 2, 'e_ie'), ('perder', 'втрачати', 2, 'e_ie'), ('pensar', 'думати', 2, 'e_ie'),
        ('merendar', 'перекушувати', 2, 'e_ie'), ('entender', 'розуміти', 2, 'e_ie'), ('empezar', 'починати', 2, 'e_ie'),
        ('despertar', 'прокидатися', 2, 'e_ie'), ('comenzar', 'починати', 2, 'e_ie'), ('cerrar', 'закривати', 2, 'e_ie'),

        # 2.2 - o -> ue
        ('volver', 'повернутися', 2, 'o_ue'), ('recordar', 'пам\'ятати', 2, 'o_ue'), ('probar', 'спробувати', 2, 'o_ue'),
        ('poder', 'могти', 2, 'o_ue'), ('morir', 'померти', 2, 'o_ue'), ('encontrar', 'знайти', 2, 'o_ue'),
        ('dormir', 'спати', 2, 'o_ue'), ('devolver', 'повернутися', 2, 'o_ue'), ('costar', 'коштувати', 2, 'o_ue'),
        ('aprobar', 'затвердити', 2, 'o_ue'), ('almorzar', 'обідати', 2, 'o_ue'),

        # 2.3 - e -> i
        ('servir', 'подавати', 2, 'e_i'), ('seguir', 'продовжувати', 2, 'e_i'), ('repetir', 'повторювати', 2, 'e_i'),
        ('reír', 'сміятися', 2, 'e_i'), ('pedir', 'запитувати', 2, 'e_i'),

        # 2.4 - u -> ue
        ('jugar', 'грати', 2, 'u_ue'),

        # 3 - неправильні
        ('coger', 'брати', 3, 'full_irreg'), ('dar', 'давати', 3, 'full_irreg'), ('estar', 'бути, знаходитися', 3, 'full_irreg'),
        ('hacer', 'робити', 3, 'full_irreg'), ('ir', 'йти', 3, 'full_irreg'), ('nacer', 'народжуватися', 3, 'full_irreg'),
        ('oír', 'чути', 3, 'full_irreg'), ('poner', 'класти', 3, 'full_irreg'), ('saber', 'знати', 3, 'full_irreg'),
        ('ser', 'бути', 3, 'full_irreg'), ('tener', 'мати', 3, 'full_irreg'), ('traer', 'приносити', 3, 'full_irreg'),
        ('ver', 'бачити', 3, 'full_irreg')
    ]

    full_irregs = {
        'coger': ['cojo', 'coges', 'coge', 'cogemos', 'cogéis', 'cogen'],
        'dar': ['doy', 'das', 'da', 'damos', 'dais', 'dan'],
        'estar': ['estoy', 'estás', 'está', 'estamos', 'estáis', 'están'],
        'hacer': ['hago', 'haces', 'hace', 'hacemos', 'hacéis', 'hacen'],
        'ir': ['voy', 'vas', 'va', 'vamos', 'vais', 'van'],
        'nacer': ['nazco', 'naces', 'nace', 'nacemos', 'nacéis', 'nacen'],
        'oír': ['oigo', 'oyes', 'oye', 'oímos', 'oís', 'oyen'],
        'poner': ['pongo', 'pones', 'pone', 'ponemos', 'ponéis', 'ponen'],
        'saber': ['sé', 'sabes', 'sabe', 'sabemos', 'sabéis', 'saben'],
        'ser': ['soy', 'eres', 'es', 'somos', 'sois', 'son'],
        'tener': ['tengo', 'tienes', 'tiene', 'tenemos', 'tenéis', 'tienen'],
        'traer': ['traigo', 'traes', 'trae', 'traemos', 'traéis', 'traen'],
        'ver': ['veo', 'ves', 've', 'vemos', 'veis', 'ven']
    }

    # Вдосконалена функція для генерації ВСІХ форм з відхиленнями (e->ie, o->ue, e->i, u->ue)
    def generate_deviation(inf, dev_type):
        # Окремо прописуємо reír через іспанські наголоси, які не піддаються простій формулі
        if inf == 'reír':
            return ['río', 'ríes', 'ríe', 'reímos', 'reís', 'ríen']

        # 1. Розбиваємо тип відхилення (наприклад, з 'o_ue' робимо target='o', repl='ue')
        # Це виправляє помилку, через яку алгоритм плутався
        target, repl = dev_type.split('_')

        # 2. Визначаємо суфікс і основу
        suffix = inf[-2:]
        stem = inf[:-2]

        endings = {
            'ar': ['o', 'as', 'a', 'amos', 'áis', 'an'],
            'er': ['o', 'es', 'e', 'emos', 'éis', 'en'],
            'ir': ['o', 'es', 'e', 'imos', 'ís', 'en']
        }
        e = endings.get(suffix, endings['ar'])
        
        # 3. Шукаємо останню цільову літеру в основі (для слів типу prEfErir)
        idx = stem.rfind(target)

        # 4. Проводимо заміну в корені
        if idx != -1:
            mutated_stem = stem[:idx] + repl + stem[idx+1:]
        else:
            mutated_stem = stem # якщо раптом нічого не знайшли
        
        # 5. Повертаємо 6 форм за "Правилом чобота" (nosotros/vosotros не змінюються)
        return [
            mutated_stem + e[0], # yo
            mutated_stem + e[1], # tú
            mutated_stem + e[2], # él/ella
            stem + e[3],         # nosotros (старий корінь)
            stem + e[4],         # vosotros (старий корінь)
            mutated_stem + e[5]  # ellos/ellas
        ]

    # Заповнення бази даних
    for inf, trans, tid, dev in verbs_data:
        cursor.execute('INSERT INTO Verbs (infinitive, translation_uk, verb_type_id) VALUES (?, ?, ?)', (inf, trans, tid))
        v_id = cursor.lastrowid
        
        forms = None
        if dev == 'full_irreg':
            forms = full_irregs.get(inf.strip())
        elif dev:
            forms = generate_deviation(inf, dev)
            
        if forms:
            cursor.execute('''INSERT INTO IrregularConjugations 
                (verb_id, form_yo, form_tu, form_el, form_nosotros, form_vosotros, form_ellos)
                VALUES (?, ?, ?, ?, ?, ?, ?)''', (v_id, *forms))

    conn.commit()
    conn.close()
    print("База успішно оновлена та готова!")

if __name__ == '__main__':
    seed_database()