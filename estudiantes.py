from database import DatabaseManager
from datetime import datetime, date
import re

class EstudianteManager:
    def __init__(self):
        self.db = DatabaseManager()
    
    def agregar_estudiante(self, datos_estudiante):
        """Agrega un nuevo estudiante al sistema"""
        try:
            # Validar datos
            if not self.validar_datos_estudiante(datos_estudiante):
                return False, "Datos inválidos"
            
            # Generar código de estudiante
            codigo = self.generar_codigo_estudiante()
            
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO estudiantes (
                    codigo_estudiante, nombres, apellidos, grado, seccion,
                    fecha_nacimiento, dni, telefono, email, direccion,
                    nombre_apoderado, telefono_apoderado, email_apoderado
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                codigo,
                datos_estudiante['nombres'],
                datos_estudiante['apellidos'],
                datos_estudiante['grado'],
                datos_estudiante.get('seccion', ''),
                datos_estudiante.get('fecha_nacimiento'),
                datos_estudiante.get('dni'),
                datos_estudiante.get('telefono'),
                datos_estudiante.get('email'),
                datos_estudiante.get('direccion'),
                datos_estudiante['nombre_apoderado'],
                datos_estudiante['telefono_apoderado'],
                datos_estudiante.get('email_apoderado')
            ))
            
            estudiante_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            # Crear pensiones automáticamente para el año actual
            self.crear_pensiones_automaticas(estudiante_id)
            
            return True, f"Estudiante registrado con código: {codigo}"
            
        except Exception as e:
            return False, f"Error al registrar estudiante: {str(e)}"
    
    def validar_datos_estudiante(self, datos):
        """Valida los datos del estudiante"""
        campos_requeridos = ['nombres', 'apellidos', 'grado', 'nombre_apoderado', 'telefono_apoderado']
        
        for campo in campos_requeridos:
            if not datos.get(campo):
                return False
        
        # Validar email si se proporciona
        if datos.get('email') and not self.validar_email(datos['email']):
            return False
        
        if datos.get('email_apoderado') and not self.validar_email(datos['email_apoderado']):
            return False
        
        return True
    
    def validar_email(self, email):
        """Valida formato de email"""
        patron = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(patron, email) is not None
    
    def generar_codigo_estudiante(self):
        """Genera un código único para el estudiante"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Obtener el último código
        cursor.execute('SELECT MAX(id) FROM estudiantes')
        ultimo_id = cursor.fetchone()[0] or 0
        
        año_actual = datetime.now().year
        nuevo_codigo = f"EST{año_actual}{ultimo_id + 1:04d}"
        
        conn.close()
        return nuevo_codigo
    
    def crear_pensiones_automaticas(self, estudiante_id):
        """Crea las pensiones automáticamente para el año académico actual"""
        from pensiones import PensionManager
        pension_manager = PensionManager()
        
        # Obtener año académico actual
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT valor FROM configuracion WHERE clave = "año_academico_actual"')
        año_actual = int(cursor.fetchone()[0])
        
        # Obtener concepto de pensión mensual
        cursor.execute('SELECT id FROM conceptos_pago WHERE tipo = "pension" AND activo = 1 LIMIT 1')
        concepto_result = cursor.fetchone()
        
        if concepto_result:
            concepto_id = concepto_result[0]
            
            # Crear pensiones para los 10 meses del año escolar (marzo a diciembre)
            for mes in range(3, 13):  # Marzo a Diciembre
                pension_manager.crear_pension(estudiante_id, concepto_id, año_actual, mes)
        
        conn.close()
    
    def buscar_estudiantes(self, criterio="", valor=""):
        """Busca estudiantes por diferentes criterios"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        if criterio and valor:
            if criterio == "codigo":
                cursor.execute('SELECT * FROM estudiantes WHERE codigo_estudiante LIKE ? AND activo = 1', (f'%{valor}%',))
            elif criterio == "nombre":
                cursor.execute('SELECT * FROM estudiantes WHERE (nombres LIKE ? OR apellidos LIKE ?) AND activo = 1', (f'%{valor}%', f'%{valor}%'))
            elif criterio == "grado":
                cursor.execute('SELECT * FROM estudiantes WHERE grado = ? AND activo = 1', (valor,))
            elif criterio == "dni":
                cursor.execute('SELECT * FROM estudiantes WHERE dni = ? AND activo = 1', (valor,))
        else:
            cursor.execute('SELECT * FROM estudiantes WHERE activo = 1 ORDER BY apellidos, nombres')
        
        estudiantes = cursor.fetchall()
        conn.close()
        
        return estudiantes
    
    def obtener_estudiante(self, estudiante_id):
        """Obtiene los datos de un estudiante específico"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM estudiantes WHERE id = ? AND activo = 1', (estudiante_id,))
        estudiante = cursor.fetchone()
        
        conn.close()
        return estudiante
    
    def actualizar_estudiante(self, estudiante_id, datos_actualizados):
        """Actualiza los datos de un estudiante"""
        try:
            if not self.validar_datos_estudiante(datos_actualizados):
                return False, "Datos inválidos"
            
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE estudiantes SET
                    nombres = ?, apellidos = ?, grado = ?, seccion = ?,
                    fecha_nacimiento = ?, dni = ?, telefono = ?, email = ?,
                    direccion = ?, nombre_apoderado = ?, telefono_apoderado = ?,
                    email_apoderado = ?
                WHERE id = ?
            ''', (
                datos_actualizados['nombres'],
                datos_actualizados['apellidos'],
                datos_actualizados['grado'],
                datos_actualizados.get('seccion', ''),
                datos_actualizados.get('fecha_nacimiento'),
                datos_actualizados.get('dni'),
                datos_actualizados.get('telefono'),
                datos_actualizados.get('email'),
                datos_actualizados.get('direccion'),
                datos_actualizados['nombre_apoderado'],
                datos_actualizados['telefono_apoderado'],
                datos_actualizados.get('email_apoderado'),
                estudiante_id
            ))
            
            conn.commit()
            conn.close()
            
            return True, "Estudiante actualizado correctamente"
            
        except Exception as e:
            return False, f"Error al actualizar estudiante: {str(e)}"
    
    def desactivar_estudiante(self, estudiante_id):
        """Desactiva un estudiante (no lo elimina físicamente)"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('UPDATE estudiantes SET activo = 0 WHERE id = ?', (estudiante_id,))
            
            conn.commit()
            conn.close()
            
            return True, "Estudiante desactivado correctamente"
            
        except Exception as e:
            return False, f"Error al desactivar estudiante: {str(e)}"