from flask import Flask, request, jsonify
import psycopg2

app = Flask(__name__)

# 10주차 실습처럼 PostgreSQL 이 설치된 노드(myserver01)의 IP 로 접속
DB = dict(host="10.0.2.3", port=5432, dbname="postgres",
          user="postgres", password="mysecretpassword")


def query(sql, params=(), fetch=False):
    conn = psycopg2.connect(**DB)
    cur = conn.cursor()
    cur.execute(sql, params)
    rows = cur.fetchall() if fetch else None
    conn.commit()
    conn.close()
    return rows


# posts 테이블은 PostgreSQL 에서 CREATE TABLE 로 미리 만들어 둠


@app.route('/api/posts', methods=['GET'])
def list_posts():
    rows = query("SELECT id, title, content FROM posts ORDER BY id DESC", fetch=True)
    return jsonify([{"id": r[0], "title": r[1], "content": r[2]} for r in rows])


@app.route('/api/posts', methods=['POST'])
def create_post():
    data = request.get_json()
    query("INSERT INTO posts (title, content) VALUES (%s, %s)", (data['title'], data['content']))
    return jsonify(result="ok")


@app.route('/api/posts/<int:post_id>', methods=['PUT'])
def update_post(post_id):
    data = request.get_json()
    query("UPDATE posts SET title=%s, content=%s WHERE id=%s", (data['title'], data['content'], post_id))
    return jsonify(result="ok")


@app.route('/api/posts/<int:post_id>', methods=['DELETE'])
def delete_post(post_id):
    query("DELETE FROM posts WHERE id=%s", (post_id,))
    return jsonify(result="ok")


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8001)
