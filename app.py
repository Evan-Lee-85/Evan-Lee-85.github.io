from flask import Flask, request, render_template, redirect, session
import pymysql

app = Flask(__name__)
# 给 session（登录通行证）加密用的一串密钥，本地学习随便写一串字符即可
app.secret_key = 'my_profile_secret_key_2026'

def get_db():
    return pymysql.connect(
        host='127.0.0.1',
        port=3306,
        user='root',
        password='123456',   # ← 改成你的 MySQL 密码
        database='my_site',
        charset='utf8mb4'
    )

# 打开网站根地址，显示登录页
@app.route('/')
def index():
    return render_template('login.html', msg='')

# 处理登录
@app.route('/login', methods=['POST'])
def login():
    user = request.form.get('user')
    pwd = request.form.get('pwd')

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT password FROM users WHERE username=%s', (user,))
    result = cursor.fetchone()
    cursor.close()
    conn.close()

    if result is None:
        return render_template('login.html', msg='账号不存在，请先注册！')
    elif result[0] != pwd:
        return render_template('login.html', msg='密码错误，请重新输入！')
    else:
        session['user'] = user   # 登录成功，发一张“已登录通行证”
        return redirect('/profile')  # 跳去个人简介主页

# 注册页和注册处理（两个逻辑共用一个地址）
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        user = request.form.get('user')
        pwd = request.form.get('pwd')

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT id FROM users WHERE username=%s', (user,))
        if cursor.fetchone() is not None:
            cursor.close()
            conn.close()
            return render_template('register.html', msg='这个账号已经被注册了！')

        cursor.execute('INSERT INTO users (username, password) VALUES (%s, %s)', (user, pwd))
        conn.commit()
        cursor.close()
        conn.close()
        return render_template('login.html', msg='注册成功！现在可以登录了')

    # 如果是直接在浏览器输入网址打开（GET），显示空白注册页
    return render_template('register.html', msg='')

# 个人简介主页（必须先登录才能看）
@app.route('/profile')
def profile():
    if 'user' not in session:
        return redirect('/')   # 没登录通行证，退回登录页

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT nickname, content, create_time FROM messages ORDER BY id DESC')
    messages = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('index.html', messages=messages)

# 提交留言（同样要求已登录）
@app.route('/message', methods=['POST'])
def add_message():
    if 'user' not in session:
        return redirect('/')

    nickname = request.form.get('nickname')
    content = request.form.get('content')

    if nickname.strip() != '' and content.strip() != '':
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('INSERT INTO messages (nickname, content) VALUES (%s, %s)', (nickname, content))
        conn.commit()
        cursor.close()
        conn.close()

    return redirect('/profile')   # 留意完留在个人简介页，不会退回登录页

# 退出登录
@app.route('/logout')
def logout():
    session.pop('user', None)     # 收走通行证
    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True, port=5001)
