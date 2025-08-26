from flask import Flask, render_template, request, redirect, url_for, flash, send_from_directory,session
from flask_session import Session
from werkzeug.security import generate_password_hash, check_password_hash
import mysql.connector
from mysql.connector import Error
import json

app = Flask(__name__)
app.secret_key = 'your_secret_key'
app.config['SESSION_TYPE'] ='filesystem'
Session(app)

db_config ={
    'host': 'localhost',
    'user': 'goku2',
    'password': '1028941717',
    'database': 'dolmi',
}

conn= mysql.connector.connect(**db_config)
cursor = conn.cursor()
#-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

@app.route('/')
def index():
    cursor.execute('SELECT *FROM credenciales')
    credenciales= cursor.fetchall()
    return render_template('index.html', credenciales=credenciales)

#Opciones usuarios-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

# Registrar usuarios
@app.route('/registro', methods=['GET', 'POST'])
def registro():
    if request.method == 'POST':
        nombre = request.form['nombre']
        email = request.form['email']
        contrasena = request.form['contrasena']
        edad = request.form['edad']
        
        hashed_password = generate_password_hash(contrasena)
        cursor.execute('INSERT INTO credenciales (nombre, email, contrasena, edad) VALUES(%s, %s, %s, %s)',(nombre, email, hashed_password, edad))
        session['rol'] = 0
        conn.commit()
        return redirect('/')
    return render_template('registro.html')


#Registro admin
@app.route('/registro_a', methods=['GET','POST'])
def registro_a():
    if request.method == 'POST':
        nombre = request.form['nombre']
        email = request.form['email']
        contrasena = request.form['contrasena']
        edad = request.form['edad']
        rol = request.form['rol']
        
        if not nombre or not contrasena:
            flash('Por favor complete todos los campos', 'danger')
            return redirect(url_for('registro_a'))
        
        try:
            conn= mysql.connector.connect(**db_config)
            cursor = conn.cursor()
            
            # Verificar si el nombre de usuario ya existe
            cursor.execute('SELECT nombre FROM credenciales WHERE nombre = %s',(nombre,))
            if cursor.fetchone():
                flash('El nombre de usuario ya esta en uso','danger')
                return redirect(url_for('registro'))
            
            hashed_password = generate_password_hash(contrasena)
            
            #Insertar nuevo usuarios
            cursor.execute('INSERT INTO credenciales (nombre, contrasena, email, edad, rol) VALUE (%s, %s, %s, %s, %s)', (nombre, hashed_password, email, edad, rol))
            conn.commit()
            session['rol'] = 1
            flash('Registrado satisfactoriamente', 'success')
            return redirect(url_for('login'))
        #except mysql.connector.Error as err:  Funciona sin esto
        #   flash(f'Error al registrar: {err}', 'danger')
        finally:
            cursor.close()
            conn.close()
    return render_template('registro_a.html')


# Login
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        contrasena = request.form['contrasena']
        
        # Verificar que los campos no estén vacíos
        if not email or not contrasena:
            flash('Por favor, completa todos los campos', 'error')
            return render_template('login.html')
        
        cursor.execute("SELECT * FROM credenciales WHERE email=%s", (email,))
        user = cursor.fetchone()
        
        if user and check_password_hash(user[3], contrasena):
            session['email'] = email
            print('Login exitoso para:', email)
            session['logged_in'] = True
            
            return redirect(url_for('index'))
        else:
            flash('Email o contraseña incorrectos. Inténtalo de nuevo.', 'error')
            return render_template('login.html')
    
    return render_template('login.html')


#Mostrar todos los usuarios
@app.route('/usuarios')
def usuarios():
    cursor.execute("SELECT * FROM credenciales")
    dolmi = cursor.fetchall()
    if session['logged_in'] == True :
        return render_template('usuarios.html', credenciales=dolmi)
    else:
        return redirect(url_for('login'))
    

#Actualizar usuario
@app.route('/actualizar_usuario/<int:id>', methods=['GET'])
def mostrar_formulario_actualizar_usuario(id):
    conn = None
    usuario = None
    try:
        conn = mysql.connector.connect(
            host='localhost',
            user='Camilo',
            password='19982611',
            database='dolmi'
        )
        cursor = conn.cursor()
        cursor.execute('SELECT nombre, email FROM credenciales WHERE id = %s', (id,))
        usuario = cursor.fetchone()
    except mysql.connector.Error as err:
        print(f"Error: {err}")
        flash('Error al obtener los datos del usuario.')
    finally:
        if conn:  
            conn.close()

    if usuario:
        return render_template(
            'actualizar_usuario.html',
            id=id,
            nombre=usuario[0],
            email=usuario[1]
        )
    else:
        return redirect(url_for('usuarios'))


@app.route('/actualizar_usuario/<int:id>', methods=['POST'])
def actualizar_usuario(id):
    nuevo_nombre = request.form['nuevo_nombre']
    nuevo_email = request.form['nuevo_email']
    nueva_contrasena = request.form['nueva_contrasena']

    if not nuevo_nombre or not nuevo_email or not nueva_contrasena:
        flash('Todos los campos son obligatorios.')
        return redirect(url_for('mostrar_formulario_actualizar_usuario', id=id))

    try:
        cursor = conn.cursor()
        cursor.execute(
            'UPDATE credenciales SET nombre = %s, email = %s, contrasena = %s WHERE id = %s',
            (nuevo_nombre, nuevo_email, nueva_contrasena, id)
        )
        conn.commit()
        flash("Usuario actualizado correctamente")
    except mysql.connector.Error as err:
        print(f"Error: {err}")
        conn.rollback()
        flash('Error al actualizar el usuario.')

    return redirect(url_for('usuarios'))


#Borrar un usuario
@app.route('/eliminar_usuario/<int:id>', methods=['POST'])
def eliminar_usuario(id):
    if 'email' in session:
        # Aquí puedes implementar la lógica de eliminación
        cursor.execute("DELETE FROM credenciales WHERE id=%s", (id,))
        conn.commit()
        return redirect(url_for('usuarios'))
    else:
        return redirect(url_for('login'))


#Mostrar un archivo protegido
@app.route('/protect')
def protect():
    if 'email' in session:
        return render_template('protect.html')
    else:
        return redirect(url_for('login'))


#Salir de sesion
@app.route('/logout')
def logout():
    session.pop('email', None)
    session['logged_in'] = False
    return redirect(url_for('index'))

#Fin Opciones usuarios-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------






#Funcionalidad pagina individuales-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

@app.route('/Inicio')
def Inicio():
    return render_template('index.html')
    pass

@app.route('/Sociales')
def Sociales():
    return render_template('Sociales.html')
    pass

@app.route('/Matemáticas')
def Matemáticas():
    return render_template('Matemáticas.html')
    pass

@app.route('/contacto')
def contacto():
    return render_template('contacto.html')
    pass

@app.route('/materias')
def materias():
    return render_template('materias.html')
    pass

@app.route('/juegos')
def juegos():
    if session['logged_in'] == True:
        return render_template('juegos.html')
    else:
        return render_template('login.html')

    
    pass

#Juego 2d
@app.route('/Exportacion/')
def Juego_2D():
    return  send_from_directory('static/Exportacion', 'DoLMi2D.html')
    pass

@app.route('/Exportacion/<path:filename>')
def serve_Juego2D_assets(filename):
    # Esto servirá los archivos .wasm, .pck y otros assets dentro de la misma ruta
    return send_from_directory('static/Exportacion', filename)

#Juego 3d
@app.route('/Dolmi_Game/')
def Juego_3D():
    return  send_from_directory('static/Dolmi_Game', 'Dolmi_game.html')
    pass

@app.route('/Dolmi_Game/<path:filename>')
def serve_Juego3D_assets(filename):
    # Esto servirá los archivos .wasm, .pck y otros assets dentro de la misma ruta
    return send_from_directory('static/Dolmi_Game', filename)

@app.route('/quiz')
def quiz():
    return render_template('quiz.html')
    pass

@app.route('/dejarsug')
def sug_visualizador():
    return render_template('dejarsug.html')
    pass

#Fin Funcionalidad pagina individuales-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

#---------------------------------------------------------------------------------
if __name__ == '__main__':
    app.run(debug=True)