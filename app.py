from flask import Flask, render_template, redirect, url_for, request
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///biblioteca.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# --- Modelos ---
libro_genero = db.Table('libro_genero',
    db.Column('libro_id', db.Integer, db.ForeignKey('libro.id'), primary_key=True),
    db.Column('genero_id', db.Integer, db.ForeignKey('genero.id'), primary_key=True)
)

class Autor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    nacionalidad = db.Column(db.String(50))
    libros = db.relationship('Libro', backref='autor', cascade="all, delete-orphan", lazy=True)

class Genero(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(50), unique=True, nullable=False)

class Libro(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(200), nullable=False)
    anio = db.Column(db.Integer)
    autor_id = db.Column(db.Integer, db.ForeignKey('autor.id'), nullable=False)
    generos = db.relationship('Genero', secondary=libro_genero, backref=db.backref('libros', lazy='dynamic'))

# --- Rutas de Gestión de Datos ---

@app.route('/')
def consultar_datos():
    autores = Autor.query.all()
    generos = Genero.query.all()
    libros = Libro.query.all()
    return render_template('index.html', autores=autores, generos=generos, libros=libros)

@app.route('/add_autor', methods=['POST'])
def add_autor():
    nombre = request.form.get('nombre')
    nacionalidad = request.form.get('nacionalidad')
    if nombre:
        nuevo_autor = Autor(nombre=nombre, nacionalidad=nacionalidad)
        db.session.add(nuevo_autor)
        db.session.commit()
    return redirect(url_for('consultar_datos'))

@app.route('/add_genero', methods=['POST'])
def add_genero():
    nombre = request.form.get('nombre')
    if nombre:
        nuevo_g = Genero(nombre=nombre)
        db.session.add(nuevo_g)
        db.session.commit()
    return redirect(url_for('consultar_datos'))

@app.route('/add_libro', methods=['POST'])
def add_libro():
    titulo = request.form.get('titulo')
    anio = request.form.get('anio')
    autor_id = request.form.get('autor_id')
    generos_ids = request.form.getlist('generos') # Captura múltiples checks
    
    if titulo and autor_id:
        autor = db.session.get(Autor, autor_id)
        lista_generos = [db.session.get(Genero, gid) for gid in generos_ids]
        nuevo_libro = Libro(titulo=titulo, anio=anio, autor=autor, generos=lista_generos)
        db.session.add(nuevo_libro)
        db.session.commit()
    return redirect(url_for('consultar_datos'))

@app.route('/eliminar_autor/<int:id>')
def eliminar_datos(id):
    autor = db.session.get(Autor, id)
    if autor:
        db.session.delete(autor)
        db.session.commit()
    return redirect(url_for('consultar_datos'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)