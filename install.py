"""
Script de instalación y configuración inicial del Sistema de Pensión de Colegio
"""

import os
import sys
import sqlite3
from datetime import datetime, date
from database import DatabaseManager
from estudiantes import EstudianteManager
from pensiones import PensionManager

def verificar_dependencias():
    """Verifica que todas las dependencias estén instaladas"""
    dependencias = ['tkinter', 'sqlite3', 'datetime', 'smtplib', 'email']
    faltantes = []
    
    for dep in dependencias:
        try:
            __import__(dep)
            print(f"✓ {dep} - OK")
        except ImportError:
            faltantes.append(dep)
            print(f"✗ {dep} - FALTANTE")
    
    if faltantes:
        print(f"\nDependencias faltantes: {', '.join(faltantes)}")
        print("Por favor, instale las dependencias faltantes antes de continuar.")
        return False
    
    print("\n✓ Todas las dependencias están instaladas correctamente.")
    return True

def crear_estructura_directorios():
    """Crea la estructura de directorios necesaria"""
    directorios = [
        'backups',
        'reportes',
        'logs',
        'exports'
    ]
    
    print("\nCreando estructura de directorios...")
    
    for directorio in directorios:
        if not os.path.exists(directorio):
            os.makedirs(directorio)
            print(f"✓ Directorio '{directorio}' creado")
        else:
            print(f"✓ Directorio '{directorio}' ya existe")

def inicializar_base_datos():
    """Inicializa la base de datos con datos de ejemplo"""
    print("\nInicializando base de datos...")
    
    try:
        db = DatabaseManager()
        print("✓ Base de datos inicializada correctamente")
        
        # Verificar que las tablas se crearon
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tablas = cursor.fetchall()
        
        print(f"✓ Se crearon {len(tablas)} tablas:")
        for tabla in tablas:
            print(f"  - {tabla[0]}")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"✗ Error al inicializar base de datos: {str(e)}")
        return False

def crear_datos_ejemplo():
    """Crea algunos datos de ejemplo para pruebas"""
    print("\n¿Desea crear datos de ejemplo para pruebas? (s/n): ", end="")
    respuesta = input().lower().strip()
    
    if respuesta == 's':
        try:
            estudiante_manager = EstudianteManager()
            pension_manager = PensionManager()
            
            # Estudiantes de ejemplo
            estudiantes_ejemplo = [
                {
                    'nombres': 'Juan Carlos',
                    'apellidos': 'Pérez García',
                    'grado': '3° Primaria',
                    'seccion': 'A',
                    'dni': '12345678',
                    'telefono': '987654321',
                    'email': 'juan.perez@email.com',
                    'direccion': 'Av. Los Olivos 123',
                    'nombre_apoderado': 'María García',
                    'telefono_apoderado': '987654322',
                    'email_apoderado': 'maria.garcia@email.com'
                },
                {
                    'nombres': 'Ana Sofía',
                    'apellidos': 'López Martínez',
                    'grado': '1° Secundaria',
                    'seccion': 'B',
                    'dni': '87654321',
                    'telefono': '987654323',
                    'email': 'ana.lopez@email.com',
                    'direccion': 'Jr. Las Flores 456',
                    'nombre_apoderado': 'Carlos López',
                    'telefono_apoderado': '987654324',
                    'email_apoderado': 'carlos.lopez@email.com'
                },
                {
                    'nombres': 'Diego Alejandro',
                    'apellidos': 'Rodríguez Silva',
                    'grado': '5° Primaria',
                    'seccion': 'A',
                    'dni': '11223344',
                    'telefono': '987654325',
                    'direccion': 'Calle Los Pinos 789',
                    'nombre_apoderado': 'Elena Silva',
                    'telefono_apoderado': '987654326',
                    'email_apoderado': 'elena.silva@email.com'
                }
            ]
            
            print("\nCreando estudiantes de ejemplo...")
            for i, estudiante in enumerate(estudiantes_ejemplo, 1):
                exito, mensaje = estudiante_manager.agregar_estudiante(estudiante)
                if exito:
                    print(f"✓ Estudiante {i} creado: {estudiante['nombres']} {estudiante['apellidos']}")
                else:
                    print(f"✗ Error al crear estudiante {i}: {mensaje}")
            
            print("✓ Datos de ejemplo creados correctamente")
            
        except Exception as e:
            print(f"✗ Error al crear datos de ejemplo: {str(e)}")

def configurar_sistema():
    """Configura parámetros iniciales del sistema"""
    print("\n=== CONFIGURACIÓN INICIAL ===")
    
    # Configurar nombre del colegio
    print("Nombre del colegio (presione Enter para usar 'Colegio San José'): ", end="")
    nombre_colegio = input().strip()
    if not nombre_colegio:
        nombre_colegio = "Colegio San José"
    
    # Configurar año académico
    año_actual = datetime.now().year
    print(f"Año académico actual (presione Enter para usar {año_actual}): ", end="")
    año_academico = input().strip()
    if not año_academico:
        año_academico = str(año_actual)
    
    # Configurar email del colegio
    print("Email del colegio (presione Enter para usar 'admin@colegio.edu'): ", end="")
    email_colegio = input().strip()
    if not email_colegio:
        email_colegio = "admin@colegio.edu"
    
    # Guardar configuración en la base de datos
    try:
        db = DatabaseManager()
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # Actualizar configuración
        configuraciones = [
            ('nombre_colegio', nombre_colegio, 'Nombre del colegio'),
            ('año_academico_actual', año_academico, 'Año académico actual'),
            ('email_colegio', email_colegio, 'Email del colegio para notificaciones')
        ]
        
        for clave, valor, descripcion in configuraciones:
            cursor.execute('''
                UPDATE configuracion 
                SET valor = ?, fecha_modificacion = CURRENT_TIMESTAMP
                WHERE clave = ?
            ''', (valor, clave))
        
        conn.commit()
        conn.close()
        
        print("\n✓ Configuración guardada correctamente:")
        print(f"  - Nombre del colegio: {nombre_colegio}")
        print(f"  - Año académico: {año_academico}")
        print(f"  - Email: {email_colegio}")
        
    except Exception as e:
        print(f"✗ Error al guardar configuración: {str(e)}")

def mostrar_resumen_instalacion():
    """Muestra un resumen de la instalación"""
    print("\n" + "="*50)
    print("INSTALACIÓN COMPLETADA")
    print("="*50)
    print("\n✓ Sistema de Pensión de Colegio instalado correctamente")
    print("\nArchivos principales:")
    print("  - main.py: Aplicación principal")
    print("  - database.py: Gestión de base de datos")
    print("  - estudiantes.py: Gestión de estudiantes")
    print("  - pensiones.py: Gestión de pensiones")
    print("  - alertas.py: Sistema de alertas")
    print("  - reportes.py: Generación de reportes")
    print("  - config.py: Configuración del sistema")
    
    print("\nDirectorios creados:")
    print("  - backups/: Respaldos automáticos")
    print("  - reportes/: Reportes generados")
    print("  - logs/: Archivos de registro")
    print("  - exports/: Exportaciones de datos")
    
    print("\nPara iniciar el sistema:")
    print("  python main.py")
    
    print("\nPrimeros pasos recomendados:")
    print("  1. Registrar estudiantes desde el menú 'Estudiantes'")
    print("  2. Generar pensiones desde el menú 'Pensiones'")
    print("  3. Configurar alertas automáticas")
    print("  4. Revisar reportes disponibles")
    
    print("\n¡El sistema está listo para usar!")

def main():
    """Función principal de instalación"""
    print("="*50)
    print("INSTALADOR - SISTEMA DE PENSIÓN DE COLEGIO")
    print("="*50)
    print("\nEste script configurará el sistema completo de gestión de pensiones.")
    print("Por favor, siga las instrucciones cuidadosamente.\n")
    
    # Paso 1: Verificar dependencias
    if not verificar_dependencias():
        sys.exit(1)
    
    # Paso 2: Crear estructura de directorios
    crear_estructura_directorios()
    
    # Paso 3: Inicializar base de datos
    if not inicializar_base_datos():
        print("Error crítico: No se pudo inicializar la base de datos.")
        sys.exit(1)
    
    # Paso 4: Configurar sistema
    configurar_sistema()
    
    # Paso 5: Crear datos de ejemplo (opcional)
    crear_datos_ejemplo()
    
    # Paso 6: Mostrar resumen
    mostrar_resumen_instalacion()

if __name__ == "__main__":
    main()