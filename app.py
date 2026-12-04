from flask import Flask, request, redirect, render_template_string
import pymysql

app = Flask(__name__)

def query(sql, args=(), fetch=False):
    conn = pymysql.connect(host="localhost", port=3307, user="crud", password="crud123",
                           database="db_buku", autocommit=True,
                           cursorclass=pymysql.cursors.DictCursor)
    with conn.cursor() as cur:
        cur.execute(sql, args)
        result = cur.fetchall() if fetch else None
    conn.close()
    return result

query("""CREATE TABLE IF NOT EXISTS buku(
    id INT AUTO_INCREMENT PRIMARY KEY,
    judul VARCHAR(150), penulis VARCHAR(100), tahun INT)""")

PAGE = """
<h2>Data Buku</h2>
<form method="get">
  <input name="q" placeholder="Cari judul/penulis" value="{{q}}">
  <button>Cari</button> <a href="/">Reset</a>
</form><br>
<form method="post" action="{{ '/edit/'+edit.id|string if edit else '/tambah' }}">
  <input name="judul" placeholder="Judul" value="{{edit.judul if edit}}" required>
  <input name="penulis" placeholder="Penulis" value="{{edit.penulis if edit}}" required>
  <input name="tahun" type="number" placeholder="Tahun" value="{{edit.tahun if edit}}" required>
  <button>{{ 'Simpan' if edit else 'Tambah' }}</button>
</form><br>
<table border="1" cellpadding="6">
<tr><th>ID</th><th>Judul</th><th>Penulis</th><th>Tahun</th><th>Aksi</th></tr>
{% for b in data %}
<tr><td>{{b.id}}</td><td>{{b.judul}}</td><td>{{b.penulis}}</td><td>{{b.tahun}}</td>
<td><a href="/?edit={{b.id}}">Edit</a> |
<a href="/hapus/{{b.id}}" onclick="return confirm('Hapus?')">Hapus</a></td></tr>
{% endfor %}
</table>
"""

@app.route("/")
def index():
    q = request.args.get("q", "")
    data = query("SELECT * FROM buku WHERE judul LIKE %s OR penulis LIKE %s",
                 (f"%{q}%", f"%{q}%"), fetch=True)
    edit = None
    eid = request.args.get("edit")
    if eid:
        rows = query("SELECT * FROM buku WHERE id=%s", (eid,), fetch=True)
        edit = rows[0] if rows else None
    return render_template_string(PAGE, data=data, q=q, edit=edit)

@app.route("/tambah", methods=["POST"])
def tambah():
    f = request.form
    query("INSERT INTO buku(judul,penulis,tahun) VALUES(%s,%s,%s)",
          (f["judul"], f["penulis"], f["tahun"]))
    return redirect("/")

@app.route("/edit/<int:id>", methods=["POST"])
def edit(id):
    f = request.form
    query("UPDATE buku SET judul=%s,penulis=%s,tahun=%s WHERE id=%s",
          (f["judul"], f["penulis"], f["tahun"], id))
    return redirect("/")

@app.route("/hapus/<int:id>")
def hapus(id):
    query("DELETE FROM buku WHERE id=%s", (id,))
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True, port=5050)