# Initialize CinemaTicket tables and add the six chosen demo movies safely.
import sqlite3
from datetime import date, timedelta
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / 'instance' / 'cinema.db'

# Demo posters from the links selected by the student. The local SVG is fallback.
MOVIES = [
    ('اودیسه', 'حماسی، ماجراجویی، فانتزی، اکشن', 172, 'پس از جنگ تروا، اودیسئوس برای بازگشت به خانه سفری خطرناک را آغاز می‌کند و در برابر موجودات افسانه‌ای و سرنوشت قرار می‌گیرد.', 'The Odyssey', 2026, 'کریستوفر نولان', 'مت دیمون، تام هالند، زندایا', 'R', 'odyssey', 'https://dx35vtwkllhj9.cloudfront.net/universalstudios/the-odyssey/images/regions/ca/onesheet.jpg'),
    ('مرد عنکبوتی: روزی کاملاً جدید', 'اکشن، ابرقهرمانی، ماجراجویی', 145, 'پیتر پارکر در دنیایی که دیگر کسی هویت واقعی او را به یاد نمی‌آورد، با تهدیدهای تازه‌ای روبه‌رو می‌شود.', 'Spider-Man: Brand New Day', 2026, 'دستین دنیل کرتون', 'تام هالند، زندایا، سیدی سینک، جان برنثال', 'PG-13', 'spiderman', 'https://spider-man-brand-new-day-tix.ca/images/spidermanbrandnewday_hoodieposter.jpg'),
    ('جان ویک', 'اکشن، جنایی، هیجان‌انگیز', 101, 'یک آدمکش حرفه‌ای بازنشسته پس از حادثه‌ای دردناک، برای انتقام به دنیای خطرناک گذشته خود بازمی‌گردد.', 'John Wick', 2014, 'چاد استاهلسکی', 'کیانو ریوز، مایکل نیکویست، ویلم دفو', 'R', 'johnwick', 'https://assets.gadgets360cdn.com/pricee/assets/product/202207/john-wick-chapter-1_1658743397.jpg'),
    ('باشگاه مشت‌زنی', 'درام، روان‌شناختی، هیجان‌انگیز', 139, 'مردی گرفتار بی‌خوابی با تایلر دردن آشنا می‌شود و باشگاهی زیرزمینی را بنا می‌کند که به‌تدریج از کنترل خارج می‌شود.', 'Fight Club', 1999, 'دیوید فینچر', 'برد پیت، ادوارد نورتون، هلنا بونهام کارتر', 'R', 'fightclub', 'https://media.kg-portal.ru/movies/f/fightclub/posters/fightclub_2.jpg'),
    ('بتمن', 'اکشن، جنایی، معمایی، ابرقهرمانی', 176, 'بتمن در تاریکی گاتهام به دنبال قاتلی مرموز می‌گردد و با فساد شهر و رازهای خانواده خود مواجه می‌شود.', 'The Batman', 2022, 'مت ریوز', 'رابرت پتینسون، زوئی کراویتز، پل دینو، کالین فارل', 'PG-13', 'batman', 'https://cdn.posteritati.com/posters/000/000/069/055/the-batman-md-web.jpg'),
    ('اوپنهایمر', 'تاریخی، زندگی‌نامه‌ای، درام', 180, 'روایت زندگی رابرت اوپنهایمر، پروژه منهتن و پیامدهای تاریخی و اخلاقی ساخت بمب اتم.', 'Oppenheimer', 2023, 'کریستوفر نولان', 'کیلین مورفی، رابرت داونی جونیور، امیلی بلانت، مت دیمون', 'R', 'oppenheimer', 'https://elcomercio.pe/resizer/v2/3LWA3BU2ABFBJOVKC7PQ4MRLKQ.jpg?auth=0b079cf70d3bd31b4299adfd5f9c20fe4e0d29da8e7a64866db9be31b079ffa3&quality=90&smart=true&width=1200'),
]

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DB_PATH, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute('PRAGMA foreign_keys = ON')
    return db

def init_db():
    with connect() as db:
        db.executescript('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS movies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            genre TEXT NOT NULL,
            duration INTEGER NOT NULL,
            description TEXT NOT NULL,
            poster_symbol TEXT NOT NULL DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS showtimes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            movie_id INTEGER NOT NULL REFERENCES movies(id),
            cinema_name TEXT NOT NULL,
            show_date TEXT NOT NULL,
            show_time TEXT NOT NULL,
            price INTEGER NOT NULL CHECK(price >= 0),
            available_seats INTEGER NOT NULL CHECK(available_seats >= 0)
        );
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL REFERENCES users(id),
            showtime_id INTEGER NOT NULL REFERENCES showtimes(id),
            quantity INTEGER NOT NULL CHECK(quantity BETWEEN 1 AND 10),
            total_price INTEGER NOT NULL CHECK(total_price >= 0),
            booking_code TEXT NOT NULL UNIQUE,
            status TEXT NOT NULL DEFAULT 'confirmed',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        ''')
        columns={row['name'] for row in db.execute('PRAGMA table_info(movies)')}
        for key,defn in {
            'english_title':'TEXT', 'release_year':'INTEGER', 'director':'TEXT',
            'cast_names':'TEXT', 'age_rating':'TEXT', 'poster_key':'TEXT',
            'poster_url':'TEXT', 'featured':'INTEGER NOT NULL DEFAULT 0'
        }.items():
            if key not in columns:
                db.execute(f'ALTER TABLE movies ADD COLUMN {key} {defn}')
        # Don't erase old rows: earlier bookings still reference their original movies.
        db.execute("UPDATE movies SET featured = 0 WHERE poster_key IS NULL")
        for title,genre,duration,description,english,year,director,cast,rating,key,url in MOVIES:
            existing = db.execute('SELECT id FROM movies WHERE poster_key = ?', (key,)).fetchone()
            if existing:
                # Keep users' bookings and custom showtimes; refresh public movie information.
                db.execute('''UPDATE movies SET title=?, genre=?, duration=?, description=?,
                    english_title=?, release_year=?, director=?, cast_names=?, age_rating=?,
                    poster_url=?, featured=1 WHERE id=?''',
                    (title,genre,duration,description,english,year,director,cast,rating,url,existing['id']))
                continue
            cur=db.execute('''INSERT INTO movies(title,genre,duration,description,poster_symbol,
                english_title,release_year,director,cast_names,age_rating,poster_key,poster_url,featured)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,1)''',
                (title,genre,duration,description,'',english,year,director,cast,rating,key,url))
            movie_id=cur.lastrowid
            for offset,clock in [(1,'17:30'),(2,'20:00'),(4,'18:15')]:
                db.execute('''INSERT INTO showtimes(movie_id,cinema_name,show_date,show_time,price,available_seats)
                    VALUES (?,?,?,?,?,?)''',
                    (movie_id, 'سینما آزادی' if movie_id%2 else 'سینما فرهنگ',
                     (date.today()+timedelta(days=offset)).isoformat(),clock,150000,30))
        db.commit()

if __name__=='__main__':
    init_db()
    print(f'Database ready: {DB_PATH}')
