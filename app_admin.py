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

def get_db_connection():
    try:
        connection =mysql.connector.connect(
            host= 'localhost',
            user= 'goku2',
            password= '1028941717',
            database= 'dolmi'
        )
        return connection
    except Error as e:
        print(f"Error al conectar a la base de datos: {e}")
        return None



#-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

#Main
@app.route('/')
def main():
    connection = get_db_connection()
    if connection:
        cursor =connection.cursor(dictionary=True)
        cursor.execute('SELECT *FROM productos')
        productos = cursor.fetchall()
        cursor.close()
        connection.close()
        return render_template('main.html', productos= productos)
    else:
        return "Error al conectar a la base de datos."






#Añadir producto al carrito
@app.route('/add_to_cart/<int:product_id>')
def ad_to_cart(product_id):
    connection = get_db_connection()
    if connection:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM productos WHERE id = %s", (product_id,))
        producto = cursor.fetchone()
        cursor.close()
        connection.close()
        
        if producto:
            cart = session.get('cart', {})
            if str(product_id) in cart:
                if cart[str(product_id)]['cantidad'] < producto ['cantidad']:
                    cart[str(product_id)]['cantidad'] +=1
                    flash(f"Aumentaste la cantidad de {producto['nombre']} en el carrito.", 'succes')
                else:
                    cart[str(product_id)]={
                        'nombre': producto['nombre'],
                        'nombre': float(producto['nombre']),
                        'cantidad': 1
                    }
                    flash(f"Agarraste {producto['nombre']} al carrito.", 'succes')
                    pass
                session['cart']=cart
            else:
                flash("producto no encontrado.", 'danger')
        else:
            flash("Error al conectar con la base de datos.", 'danger')
        return redirect(url_for('main'))





#Mostrar en el carrito de compras
@app.route('/cart', methods=['GET','POST'])
def pyment():
    cart =session.get('cart', {})
    total =sum(item['precio'] * item['cantidad'] for item in cart.values())
    return render_template('cart.html', cart=cart, total=total)






#Mostrar metodos de pago
@app.route('/cart', methods=['GET','POST'])
def pyment():
    cart =session.get('cart', {})
    if not cart:
        flash("El carrito está vacío.", 'warning')
        return redirect(url_for('main'))

    total= sum(item['precio'] * item['cantidad'] for item in cart.values())
    return render_template('payment.html', total=total)


#Ruta para confirmar el pago
@app.route('/confirm_payment', methods=['POST'])
def confirm_payment():
    payment_method = request.form.get('payment_method')
    reference_numer = request.form.get('numero_referncia')
    cart = session.get('cart', {})
    
    if not cart:
        flash ("El carrito está vacío.", 'warning')
        return redirect(url_for('main'))
    total= sum(item['precio'] * item['cantidad'] for item in cart.values())
    
    connection = get_db_connection()
    if connection:
        cursor = connection.cursor()
        
        #Guardar el pago y la referencia en la tabla de ventas
        for product_id, item in cart.items():
            cursor.execute("INSERT INTO ventas (producto_id, metodo_pago, numero_referencia, total) VALUES (%s, %s, %s, %s)", 
            (product_id, payment_method, reference_numer, item['precio']* item['cantidad'])
        )

        #Actualizar el stock
        cursor.execute(
            "UPDATE productos SET cantidad = cantidad - %s WHERE id =%s",
            (item['cantidad'], product_id)
        )

        connection.commit()
        cursor.close()
        connection.close()
        
        #Limpiar el carrito
        session.pop('cart', None)
        
        flash("Gracias por su compra.",'success')
        return redirect(url_for('main'))
    else:
        flash("Error al conectar a la base de datos.",'danger')
        return redirect(url_for('cart'))
    

#Eliminar un producto del carrito