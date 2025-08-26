CREATE DATABASE IF NOT EXISTS dolmi ;
USE dolmi;

CREATE TABLE IF NOT EXISTS credenciales(
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    email VARCHAR(100)  NOT NULL UNIQUE,
    contrasena VARCHAR(255) NOT NULL,
    edad VARCHAR(100)  NOT NULL,
    rol TINYINT NOT NULL,
    UNIQUE(nombre)
);


CREATE TABLE IF NOT EXISTS contactenos(
    id INT AUTO_INCREMENT PRIMARY KEY,
    correos_resividos INT,
    preguntas INT
);


CREATE TABLE IF NOT EXISTS sugerencias(
    id INT AUTO_INCREMENT PRIMARY KEY,
    cantidad_sugerencias  INT,
    sugerencias_positivas INT,
    sugerencias_negativas INT
);

CREATE TABLE IF NOT EXISTS ventas(
    id INT AUTO_INCREMENT PRIMARY KEY,
    ventas INT
);

CREATE TABLE IF NOT EXISTS planes(
    id INT AUTO_INCREMENT PRIMARY KEY,
    pse INT,
    nequi INT,
    Davplata INT
);

CREATE TABLE IF NOT EXISTS productos(
    id INT AUTO_INCREMENT PRIMARY KEY,
    referencia VARCHAR(100) NOT NULL,
    nombre_producto VARCHAR(100) NOT NULL,
    imagen VARCHAR(255),
    decripcion TEXT
);

CREATE USER IF NOT EXISTS 'Camilo'@'localhost' IDENTIFIED BY '19982611';
GRANT ALL PRIVILEGES ON dolmi.* TO 'Camilo'@'localhost';
FLUSH PRIVILEGES;