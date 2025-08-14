from database import DatabaseManager
from datetime import datetime, date, timedelta
import calendar

class PensionManager:
    def __init__(self):
        self.db = DatabaseManager()
    
    def crear_pension(self, estudiante_id, concepto_id, año, mes, descuento=0):
        """Crea una nueva pensión para un estudiante"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            # Verificar si ya existe la pensión
            cursor.execute('''
                SELECT id FROM pensiones 
                WHERE estudiante_id = ? AND concepto_id = ? AND año_academico = ? AND mes = ?
            ''', (estudiante_id, concepto_id, año, mes))
            
            if cursor.fetchone():
                conn.close()
                return False, "La pensión ya existe para este período"
            
            # Obtener monto base del concepto
            cursor.execute('SELECT monto_base FROM conceptos_pago WHERE id = ?', (concepto_id,))
            monto_base = cursor.fetchone()[0]
            
            # Calcular monto final
            monto_final = monto_base - descuento
            
            # Calcular fecha de vencimiento (día 15 del mes)
            fecha_vencimiento = date(año, mes, 15)
            
            cursor.execute('''
                INSERT INTO pensiones (
                    estudiante_id, concepto_id, año_academico, mes,
                    monto, descuento, monto_final, fecha_vencimiento
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (estudiante_id, concepto_id, año, mes, monto_base, descuento, monto_final, fecha_vencimiento))
            
            pension_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            return True, f"Pensión creada con ID: {pension_id}"
            
        except Exception as e:
            return False, f"Error al crear pensión: {str(e)}"
    
    def obtener_pensiones_estudiante(self, estudiante_id, año=None):
        """Obtiene todas las pensiones de un estudiante"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        if año:
            cursor.execute('''
                SELECT p.*, c.nombre as concepto_nombre, e.nombres, e.apellidos, e.codigo_estudiante
                FROM pensiones p
                JOIN conceptos_pago c ON p.concepto_id = c.id
                JOIN estudiantes e ON p.estudiante_id = e.id
                WHERE p.estudiante_id = ? AND p.año_academico = ?
                ORDER BY p.año_academico DESC, p.mes ASC
            ''', (estudiante_id, año))
        else:
            cursor.execute('''
                SELECT p.*, c.nombre as concepto_nombre, e.nombres, e.apellidos, e.codigo_estudiante
                FROM pensiones p
                JOIN conceptos_pago c ON p.concepto_id = c.id
                JOIN estudiantes e ON p.estudiante_id = e.id
                WHERE p.estudiante_id = ?
                ORDER BY p.año_academico DESC, p.mes ASC
            ''', (estudiante_id,))
        
        pensiones = cursor.fetchall()
        conn.close()
        
        return pensiones
    
    def obtener_pensiones_pendientes(self):
        """Obtiene todas las pensiones pendientes de pago"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT p.*, c.nombre as concepto_nombre, e.nombres, e.apellidos, e.codigo_estudiante
            FROM pensiones p
            JOIN conceptos_pago c ON p.concepto_id = c.id
            JOIN estudiantes e ON p.estudiante_id = e.id
            WHERE p.estado = 'pendiente' AND e.activo = 1
            ORDER BY p.fecha_vencimiento ASC
        ''')
        
        pensiones = cursor.fetchall()
        conn.close()
        
        return pensiones
    
    def obtener_pensiones_vencidas(self):
        """Obtiene todas las pensiones vencidas"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        fecha_actual = date.today()
        
        cursor.execute('''
            SELECT p.*, c.nombre as concepto_nombre, e.nombres, e.apellidos, e.codigo_estudiante,
                   (julianday(?) - julianday(p.fecha_vencimiento)) as dias_vencido
            FROM pensiones p
            JOIN conceptos_pago c ON p.concepto_id = c.id
            JOIN estudiantes e ON p.estudiante_id = e.id
            WHERE p.estado = 'pendiente' AND p.fecha_vencimiento < ? AND e.activo = 1
            ORDER BY p.fecha_vencimiento ASC
        ''', (fecha_actual, fecha_actual))
        
        pensiones = cursor.fetchall()
        conn.close()
        
        return pensiones
    
    def obtener_pensiones_por_vencer(self, dias=5):
        """Obtiene pensiones que están por vencer en los próximos días"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        fecha_actual = date.today()
        fecha_limite = fecha_actual + timedelta(days=dias)
        
        cursor.execute('''
            SELECT p.*, c.nombre as concepto_nombre, e.nombres, e.apellidos, e.codigo_estudiante,
                   (julianday(p.fecha_vencimiento) - julianday(?)) as dias_restantes
            FROM pensiones p
            JOIN conceptos_pago c ON p.concepto_id = c.id
            JOIN estudiantes e ON p.estudiante_id = e.id
            WHERE p.estado = 'pendiente' 
                AND p.fecha_vencimiento BETWEEN ? AND ?
                AND e.activo = 1
            ORDER BY p.fecha_vencimiento ASC
        ''', (fecha_actual, fecha_actual, fecha_limite))
        
        pensiones = cursor.fetchall()
        conn.close()
        
        return pensiones
    
    def registrar_pago(self, pension_id, monto_pagado, metodo_pago, numero_recibo="", observaciones="", usuario="Sistema"):
        """Registra un pago para una pensión"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            # Verificar que la pensión existe y está pendiente
            cursor.execute('SELECT monto_final, estado FROM pensiones WHERE id = ?', (pension_id,))
            pension_data = cursor.fetchone()
            
            if not pension_data:
                return False, "Pensión no encontrada"
            
            monto_final, estado = pension_data
            
            if estado == 'pagado':
                return False, "La pensión ya está pagada"
            
            # Verificar que el monto pagado sea correcto
            if monto_pagado < monto_final:
                return False, f"Monto insuficiente. Se requiere: S/ {monto_final}"
            
            # Registrar el pago
            fecha_pago = datetime.now()
            
            cursor.execute('''
                INSERT INTO pagos (
                    pension_id, monto_pagado, fecha_pago, metodo_pago,
                    numero_recibo, observaciones, usuario
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (pension_id, monto_pagado, fecha_pago, metodo_pago, numero_recibo, observaciones, usuario))
            
            # Actualizar estado de la pensión
            cursor.execute('UPDATE pensiones SET estado = "pagado" WHERE id = ?', (pension_id,))
            
            pago_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            return True, f"Pago registrado correctamente. ID: {pago_id}"
            
        except Exception as e:
            return False, f"Error al registrar pago: {str(e)}"
    
    def aplicar_descuento(self, pension_id, descuento, motivo=""):
        """Aplica un descuento a una pensión"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            # Obtener datos de la pensión
            cursor.execute('SELECT monto, estado FROM pensiones WHERE id = ?', (pension_id,))
            pension_data = cursor.fetchone()
            
            if not pension_data:
                return False, "Pensión no encontrada"
            
            monto_base, estado = pension_data
            
            if estado == 'pagado':
                return False, "No se puede aplicar descuento a una pensión ya pagada"
            
            # Calcular nuevo monto final
            nuevo_monto_final = monto_base - descuento
            
            if nuevo_monto_final < 0:
                return False, "El descuento no puede ser mayor al monto base"
            
            # Actualizar la pensión
            cursor.execute('''
                UPDATE pensiones 
                SET descuento = ?, monto_final = ?
                WHERE id = ?
            ''', (descuento, nuevo_monto_final, pension_id))
            
            conn.commit()
            conn.close()
            
            return True, f"Descuento aplicado. Nuevo monto: S/ {nuevo_monto_final}"
            
        except Exception as e:
            return False, f"Error al aplicar descuento: {str(e)}"
    
    def generar_pensiones_masivas(self, año, mes, grados=None):
        """Genera pensiones masivamente para todos los estudiantes activos"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            # Obtener concepto de pensión mensual
            cursor.execute('SELECT id FROM conceptos_pago WHERE tipo = "pension" AND activo = 1 LIMIT 1')
            concepto_result = cursor.fetchone()
            
            if not concepto_result:
                return False, "No se encontró concepto de pensión activo"
            
            concepto_id = concepto_result[0]
            
            # Obtener estudiantes activos
            if grados:
                placeholders = ','.join(['?' for _ in grados])
                cursor.execute(f'SELECT id FROM estudiantes WHERE activo = 1 AND grado IN ({placeholders})', grados)
            else:
                cursor.execute('SELECT id FROM estudiantes WHERE activo = 1')
            
            estudiantes = cursor.fetchall()
            
            pensiones_creadas = 0
            errores = []
            
            for (estudiante_id,) in estudiantes:
                exito, mensaje = self.crear_pension(estudiante_id, concepto_id, año, mes)
                if exito:
                    pensiones_creadas += 1
                else:
                    errores.append(f"Estudiante {estudiante_id}: {mensaje}")
            
            conn.close()
            
            return True, f"Se crearon {pensiones_creadas} pensiones. Errores: {len(errores)}"
            
        except Exception as e:
            return False, f"Error en generación masiva: {str(e)}"
    
    def actualizar_estados_pensiones(self):
        """Actualiza automáticamente los estados de las pensiones según fechas"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            fecha_actual = date.today()
            
            # Marcar como vencidas las pensiones pendientes que pasaron la fecha
            cursor.execute('''
                UPDATE pensiones 
                SET estado = 'vencido'
                WHERE estado = 'pendiente' AND fecha_vencimiento < ?
            ''', (fecha_actual,))
            
            pensiones_actualizadas = cursor.rowcount
            
            conn.commit()
            conn.close()
            
            return True, f"Se actualizaron {pensiones_actualizadas} pensiones"
            
        except Exception as e:
            return False, f"Error al actualizar estados: {str(e)}"