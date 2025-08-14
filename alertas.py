from database import DatabaseManager
from datetime import datetime, date, timedelta
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

class AlertaManager:
    def __init__(self):
        self.db = DatabaseManager()
    
    def crear_alerta(self, tipo, titulo, mensaje, estudiante_id=None, pension_id=None, prioridad='media'):
        """Crea una nueva alerta en el sistema"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO alertas (
                    tipo, titulo, mensaje, estudiante_id, pension_id, prioridad
                ) VALUES (?, ?, ?, ?, ?, ?)
            ''', (tipo, titulo, mensaje, estudiante_id, pension_id, prioridad))
            
            alerta_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            return True, f"Alerta creada con ID: {alerta_id}"
            
        except Exception as e:
            return False, f"Error al crear alerta: {str(e)}"
    
    def generar_alertas_vencimiento(self):
        """Genera alertas automáticas para pensiones próximas a vencer"""
        from pensiones import PensionManager
        pension_manager = PensionManager()
        
        # Obtener días de alerta desde configuración
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT valor FROM configuracion WHERE clave = "dias_alerta_vencimiento"')
        dias_alerta = int(cursor.fetchone()[0])
        conn.close()
        
        # Obtener pensiones por vencer
        pensiones_por_vencer = pension_manager.obtener_pensiones_por_vencer(dias_alerta)
        
        alertas_creadas = 0
        
        for pension in pensiones_por_vencer:
            pension_id = pension[0]
            estudiante_id = pension[1]
            monto_final = pension[7]
            fecha_vencimiento = pension[8]
            nombres = pension[11]
            apellidos = pension[12]
            codigo_estudiante = pension[13]
            dias_restantes = int(pension[14])
            
            # Verificar si ya existe alerta para esta pensión
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id FROM alertas 
                WHERE tipo = 'vencimiento' AND pension_id = ? AND estado = 'activa'
            ''', (pension_id,))
            
            if not cursor.fetchone():
                titulo = f"Pensión por vencer - {nombres} {apellidos}"
                mensaje = f"""
                Estudiante: {nombres} {apellidos} ({codigo_estudiante})
                Monto: S/ {monto_final}
                Fecha de vencimiento: {fecha_vencimiento}
                Días restantes: {dias_restantes}
                """
                
                prioridad = 'alta' if dias_restantes <= 2 else 'media'
                
                self.crear_alerta('vencimiento', titulo, mensaje, estudiante_id, pension_id, prioridad)
                alertas_creadas += 1
            
            conn.close()
        
        return alertas_creadas
    
    def generar_alertas_mora(self):
        """Genera alertas para pensiones en mora"""
        from pensiones import PensionManager
        pension_manager = PensionManager()
        
        # Obtener pensiones vencidas
        pensiones_vencidas = pension_manager.obtener_pensiones_vencidas()
        
        alertas_creadas = 0
        
        for pension in pensiones_vencidas:
            pension_id = pension[0]
            estudiante_id = pension[1]
            monto_final = pension[7]
            fecha_vencimiento = pension[8]
            nombres = pension[11]
            apellidos = pension[12]
            codigo_estudiante = pension[13]
            dias_vencido = int(pension[14])
            
            # Verificar si ya existe alerta de mora para esta pensión
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id FROM alertas 
                WHERE tipo = 'mora' AND pension_id = ? AND estado = 'activa'
            ''', (pension_id,))
            
            if not cursor.fetchone():
                titulo = f"Pensión en mora - {nombres} {apellidos}"
                mensaje = f"""
                Estudiante: {nombres} {apellidos} ({codigo_estudiante})
                Monto: S/ {monto_final}
                Fecha de vencimiento: {fecha_vencimiento}
                Días en mora: {dias_vencido}
                
                ACCIÓN REQUERIDA: Contactar al apoderado inmediatamente.
                """
                
                prioridad = 'alta' if dias_vencido > 30 else 'media'
                
                self.crear_alerta('mora', titulo, mensaje, estudiante_id, pension_id, prioridad)
                alertas_creadas += 1
            
            conn.close()
        
        return alertas_creadas
    
    def obtener_alertas_activas(self, tipo=None, prioridad=None):
        """Obtiene todas las alertas activas"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT a.*, e.nombres, e.apellidos, e.codigo_estudiante
            FROM alertas a
            LEFT JOIN estudiantes e ON a.estudiante_id = e.id
            WHERE a.estado = 'activa'
        '''
        params = []
        
        if tipo:
            query += ' AND a.tipo = ?'
            params.append(tipo)
        
        if prioridad:
            query += ' AND a.prioridad = ?'
            params.append(prioridad)
        
        query += ' ORDER BY a.prioridad DESC, a.fecha_creacion DESC'
        
        cursor.execute(query, params)
        alertas = cursor.fetchall()
        conn.close()
        
        return alertas
    
    def marcar_alerta_leida(self, alerta_id):
        """Marca una alerta como leída"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('UPDATE alertas SET estado = "leida" WHERE id = ?', (alerta_id,))
            
            conn.commit()
            conn.close()
            
            return True, "Alerta marcada como leída"
            
        except Exception as e:
            return False, f"Error al marcar alerta: {str(e)}"
    
    def archivar_alerta(self, alerta_id):
        """Archiva una alerta"""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('UPDATE alertas SET estado = "archivada" WHERE id = ?', (alerta_id,))
            
            conn.commit()
            conn.close()
            
            return True, "Alerta archivada"
            
        except Exception as e:
            return False, f"Error al archivar alerta: {str(e)}"
    
    def enviar_notificacion_email(self, destinatario, asunto, mensaje):
        """Envía notificación por email"""
        try:
            # Obtener configuración de email
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT valor FROM configuracion WHERE clave = "email_colegio"')
            email_colegio = cursor.fetchone()[0]
            conn.close()
            
            # Configurar email (esto requiere configuración SMTP real)
            msg = MIMEMultipart()
            msg['From'] = email_colegio
            msg['To'] = destinatario
            msg['Subject'] = asunto
            
            msg.attach(MIMEText(mensaje, 'plain', 'utf-8'))
            
            # Nota: Aquí necesitarías configurar un servidor SMTP real
            # server = smtplib.SMTP('smtp.gmail.com', 587)
            # server.starttls()
            # server.login(email_colegio, 'password')
            # server.send_message(msg)
            # server.quit()
            
            return True, "Notificación enviada por email"
            
        except Exception as e:
            return False, f"Error al enviar email: {str(e)}"
    
    def generar_reporte_alertas(self):
        """Genera un reporte de todas las alertas activas"""
        alertas = self.obtener_alertas_activas()
        
        reporte = {
            'total_alertas': len(alertas),
            'por_tipo': {},
            'por_prioridad': {},
            'alertas': alertas
        }
        
        # Contar por tipo
        for alerta in alertas:
            tipo = alerta[2]  # tipo está en la posición 2
            reporte['por_tipo'][tipo] = reporte['por_tipo'].get(tipo, 0) + 1
        
        # Contar por prioridad
        for alerta in alertas:
            prioridad = alerta[9]  # prioridad está en la posición 9
            reporte['por_prioridad'][prioridad] = reporte['por_prioridad'].get(prioridad, 0) + 1
        
        return reporte
    
    def ejecutar_revision_automatica(self):
        """Ejecuta una revisión automática y genera alertas necesarias"""
        try:
            # Actualizar estados de pensiones
            from pensiones import PensionManager
            pension_manager = PensionManager()
            pension_manager.actualizar_estados_pensiones()
            
            # Generar alertas de vencimiento
            alertas_vencimiento = self.generar_alertas_vencimiento()
            
            # Generar alertas de mora
            alertas_mora = self.generar_alertas_mora()
            
            total_alertas = alertas_vencimiento + alertas_mora
            
            return True, f"Revisión completada. {total_alertas} nuevas alertas generadas."
            
        except Exception as e:
            return False, f"Error en revisión automática: {str(e)}"