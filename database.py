import sqlite3
from datetime import datetime, timedelta
import os

class DatabaseManager:
    def __init__(self, db_name="pension_colegio.db"):
        self.db_name = db_name
        self.init_database()
    
    def get_connection(self):
        return sqlite3.connect(self.db_name)
    
    def init_database(self):
        """Inicializa la base de datos con todas las tablas necesarias"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Tabla de estudiantes
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS estudiantes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                codigo_estudiante TEXT UNIQUE NOT NULL,
                nombres TEXT NOT NULL,
                apellidos TEXT NOT NULL,
                grado TEXT NOT NULL,
                seccion TEXT,
                fecha_nacimiento DATE,
                dni TEXT UNIQUE,
                telefono TEXT,
                email TEXT,
                direccion TEXT,
                nombre_apoderado TEXT NOT NULL,
                telefono_apoderado TEXT NOT NULL,
                email_apoderado TEXT,
                fecha_registro DATETIME DEFAULT CURRENT_TIMESTAMP,
                activo BOOLEAN DEFAULT 1
            )
        ''')
        
        # Tabla de conceptos de pago
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS conceptos_pago (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                descripcion TEXT,
                monto_base DECIMAL(10,2) NOT NULL,
                tipo TEXT NOT NULL, -- 'pension', 'matricula', 'otros'
                activo BOOLEAN DEFAULT 1
            )
        ''')
        
        # Tabla de pensiones
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS pensiones (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                estudiante_id INTEGER NOT NULL,
                concepto_id INTEGER NOT NULL,
                año_academico INTEGER NOT NULL,
                mes INTEGER NOT NULL,
                monto DECIMAL(10,2) NOT NULL,
                descuento DECIMAL(10,2) DEFAULT 0,
                monto_final DECIMAL(10,2) NOT NULL,
                fecha_vencimiento DATE NOT NULL,
                estado TEXT DEFAULT 'pendiente', -- 'pendiente', 'pagado', 'vencido'
                fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (estudiante_id) REFERENCES estudiantes (id),
                FOREIGN KEY (concepto_id) REFERENCES conceptos_pago (id)
            )
        ''')
        
        # Tabla de pagos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS pagos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pension_id INTEGER NOT NULL,
                monto_pagado DECIMAL(10,2) NOT NULL,
                fecha_pago DATETIME NOT NULL,
                metodo_pago TEXT NOT NULL, -- 'efectivo', 'tarjeta', 'transferencia'
                numero_recibo TEXT,
                observaciones TEXT,
                usuario TEXT,
                fecha_registro DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (pension_id) REFERENCES pensiones (id)
            )
        ''')
        
        # Tabla de alertas
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS alertas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tipo TEXT NOT NULL, -- 'vencimiento', 'mora', 'beca'
                titulo TEXT NOT NULL,
                mensaje TEXT NOT NULL,
                estudiante_id INTEGER,
                pension_id INTEGER,
                fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP,
                fecha_vencimiento DATETIME,
                estado TEXT DEFAULT 'activa', -- 'activa', 'leida', 'archivada'
                prioridad TEXT DEFAULT 'media', -- 'alta', 'media', 'baja'
                FOREIGN KEY (estudiante_id) REFERENCES estudiantes (id),
                FOREIGN KEY (pension_id) REFERENCES pensiones (id)
            )
        ''')
        
        # Tabla de configuración
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS configuracion (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                clave TEXT UNIQUE NOT NULL,
                valor TEXT NOT NULL,
                descripcion TEXT,
                fecha_modificacion DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
        
        # Insertar datos iniciales
        self.insert_initial_data()
    
    def insert_initial_data(self):
        """Inserta datos iniciales de configuración y conceptos"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Configuración inicial
        config_data = [
            ('dias_alerta_vencimiento', '5', 'Días antes del vencimiento para mostrar alerta'),
            ('dias_mora', '30', 'Días después del vencimiento para considerar mora'),
            ('email_colegio', 'admin@colegio.edu', 'Email del colegio para notificaciones'),
            ('nombre_colegio', 'Colegio San José', 'Nombre del colegio'),
            ('año_academico_actual', '2025', 'Año académico actual')
        ]
        
        for clave, valor, descripcion in config_data:
            cursor.execute('''
                INSERT OR IGNORE INTO configuracion (clave, valor, descripcion)
                VALUES (?, ?, ?)
            ''', (clave, valor, descripcion))
        
        # Conceptos de pago iniciales
        conceptos_data = [
            ('Pensión Mensual', 'Pago mensual de pensión escolar', 350.00, 'pension'),
            ('Matrícula', 'Pago de matrícula anual', 500.00, 'matricula'),
            ('Materiales Educativos', 'Libros y materiales escolares', 150.00, 'otros'),
            ('Seguro Escolar', 'Seguro estudiantil anual', 80.00, 'otros')
        ]
        
        for nombre, descripcion, monto, tipo in conceptos_data:
            cursor.execute('''
                INSERT OR IGNORE INTO conceptos_pago (nombre, descripcion, monto_base, tipo)
                VALUES (?, ?, ?, ?)
            ''', (nombre, descripcion, monto, tipo))
        
        conn.commit()
        conn.close()