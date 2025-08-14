from database import DatabaseManager
from datetime import datetime, date, timedelta
import json

class ReporteManager:
    def __init__(self):
        self.db = DatabaseManager()
    
    def reporte_pagos_por_periodo(self, fecha_inicio, fecha_fin):
        """Genera reporte de pagos en un período específico"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                p.fecha_pago,
                p.monto_pagado,
                p.metodo_pago,
                p.numero_recibo,
                e.codigo_estudiante,
                e.nombres,
                e.apellidos,
                e.grado,
                c.nombre as concepto,
                pen.mes,
                pen.año_academico
            FROM pagos p
            JOIN pensiones pen ON p.pension_id = pen.id
            JOIN estudiantes e ON pen.estudiante_id = e.id
            JOIN conceptos_pago c ON pen.concepto_id = c.id
            WHERE DATE(p.fecha_pago) BETWEEN ? AND ?
            ORDER BY p.fecha_pago DESC
        ''', (fecha_inicio, fecha_fin))
        
        pagos = cursor.fetchall()
        
        # Calcular totales
        total_efectivo = sum(pago[1] for pago in pagos if pago[2] == 'efectivo')
        total_tarjeta = sum(pago[1] for pago in pagos if pago[2] == 'tarjeta')
        total_transferencia = sum(pago[1] for pago in pagos if pago[2] == 'transferencia')
        total_general = sum(pago[1] for pago in pagos)
        
        conn.close()
        
        return {
            'periodo': f"{fecha_inicio} - {fecha_fin}",
            'total_pagos': len(pagos),
            'total_efectivo': total_efectivo,
            'total_tarjeta': total_tarjeta,
            'total_transferencia': total_transferencia,
            'total_general': total_general,
            'pagos': pagos
        }
    
    def reporte_morosos(self):
        """Genera reporte de estudiantes morosos"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        fecha_actual = date.today()
        
        cursor.execute('''
            SELECT 
                e.codigo_estudiante,
                e.nombres,
                e.apellidos,
                e.grado,
                e.telefono_apoderado,
                e.email_apoderado,
                COUNT(pen.id) as pensiones_vencidas,
                SUM(pen.monto_final) as deuda_total,
                MIN(pen.fecha_vencimiento) as primera_fecha_vencida,
                MAX(pen.fecha_vencimiento) as ultima_fecha_vencida
            FROM estudiantes e
            JOIN pensiones pen ON e.id = pen.estudiante_id
            WHERE pen.estado = 'pendiente' 
                AND pen.fecha_vencimiento < ?
                AND e.activo = 1
            GROUP BY e.id
            ORDER BY deuda_total DESC, primera_fecha_vencida ASC
        ''', (fecha_actual,))
        
        morosos = cursor.fetchall()
        
        # Calcular estadísticas
        total_morosos = len(morosos)
        deuda_total = sum(moroso[7] for moroso in morosos)
        
        conn.close()
        
        return {
            'fecha_reporte': fecha_actual.strftime('%Y-%m-%d'),
            'total_morosos': total_morosos,
            'deuda_total': deuda_total,
            'morosos': morosos
        }
    
    def reporte_ingresos_mensuales(self, año):
        """Genera reporte de ingresos mensuales por año"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                strftime('%m', p.fecha_pago) as mes,
                COUNT(p.id) as cantidad_pagos,
                SUM(p.monto_pagado) as total_mes
            FROM pagos p
            WHERE strftime('%Y', p.fecha_pago) = ?
            GROUP BY strftime('%m', p.fecha_pago)
            ORDER BY mes
        ''', (str(año),))
        
        ingresos_mensuales = cursor.fetchall()
        
        # Crear array con todos los meses (incluso los que no tienen pagos)
        meses = ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio',
                'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre']
        
        reporte_completo = []
        total_año = 0
        
        for i in range(1, 13):
            mes_str = f"{i:02d}"
            mes_data = next((ing for ing in ingresos_mensuales if ing[0] == mes_str), None)
            
            if mes_data:
                cantidad = mes_data[1]
                total = mes_data[2]
            else:
                cantidad = 0
                total = 0
            
            reporte_completo.append({
                'mes': meses[i-1],
                'numero_mes': i,
                'cantidad_pagos': cantidad,
                'total': total
            })
            
            total_año += total
        
        conn.close()
        
        return {
            'año': año,
            'total_año': total_año,
            'ingresos_mensuales': reporte_completo
        }
    
    def reporte_estudiantes_por_grado(self):
        """Genera reporte de estudiantes agrupados por grado"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                grado,
                COUNT(*) as total_estudiantes,
                COUNT(CASE WHEN activo = 1 THEN 1 END) as estudiantes_activos,
                COUNT(CASE WHEN activo = 0 THEN 1 END) as estudiantes_inactivos
            FROM estudiantes
            GROUP BY grado
            ORDER BY grado
        ''')
        
        grados = cursor.fetchall()
        
        total_general = sum(grado[1] for grado in grados)
        total_activos = sum(grado[2] for grado in grados)
        
        conn.close()
        
        return {
            'total_estudiantes': total_general,
            'total_activos': total_activos,
            'por_grado': grados
        }
    
    def reporte_pensiones_pendientes(self):
        """Genera reporte de pensiones pendientes de pago"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                pen.año_academico,
                pen.mes,
                COUNT(*) as cantidad_pendientes,
                SUM(pen.monto_final) as monto_total_pendiente
            FROM pensiones pen
            JOIN estudiantes e ON pen.estudiante_id = e.id
            WHERE pen.estado = 'pendiente' AND e.activo = 1
            GROUP BY pen.año_academico, pen.mes
            ORDER BY pen.año_academico DESC, pen.mes ASC
        ''')
        
        pendientes_por_mes = cursor.fetchall()
        
        # Obtener detalle por estudiante
        cursor.execute('''
            SELECT 
                e.codigo_estudiante,
                e.nombres,
                e.apellidos,
                e.grado,
                pen.año_academico,
                pen.mes,
                pen.monto_final,
                pen.fecha_vencimiento,
                c.nombre as concepto
            FROM pensiones pen
            JOIN estudiantes e ON pen.estudiante_id = e.id
            JOIN conceptos_pago c ON pen.concepto_id = c.id
            WHERE pen.estado = 'pendiente' AND e.activo = 1
            ORDER BY pen.fecha_vencimiento ASC
        ''')
        
        detalle_pendientes = cursor.fetchall()
        
        total_pendientes = len(detalle_pendientes)
        monto_total = sum(pension[6] for pension in detalle_pendientes)
        
        conn.close()
        
        return {
            'total_pensiones_pendientes': total_pendientes,
            'monto_total_pendiente': monto_total,
            'resumen_por_mes': pendientes_por_mes,
            'detalle': detalle_pendientes
        }
    
    def reporte_becas_descuentos(self, año=None):
        """Genera reporte de becas y descuentos aplicados"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT 
                e.codigo_estudiante,
                e.nombres,
                e.apellidos,
                e.grado,
                pen.año_academico,
                pen.mes,
                pen.monto,
                pen.descuento,
                pen.monto_final,
                c.nombre as concepto
            FROM pensiones pen
            JOIN estudiantes e ON pen.estudiante_id = e.id
            JOIN conceptos_pago c ON pen.concepto_id = c.id
            WHERE pen.descuento > 0
        '''
        
        params = []
        if año:
            query += ' AND pen.año_academico = ?'
            params.append(año)
        
        query += ' ORDER BY pen.descuento DESC'
        
        cursor.execute(query, params)
        descuentos = cursor.fetchall()
        
        total_descuentos = sum(desc[7] for desc in descuentos)
        total_estudiantes_beneficiados = len(set(desc[0] for desc in descuentos))
        
        conn.close()
        
        return {
            'año': año or 'Todos',
            'total_descuentos_aplicados': total_descuentos,
            'total_estudiantes_beneficiados': total_estudiantes_beneficiados,
            'cantidad_descuentos': len(descuentos),
            'detalle': descuentos
        }
    
    def dashboard_resumen(self):
        """Genera un resumen para el dashboard principal"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Estudiantes activos
        cursor.execute('SELECT COUNT(*) FROM estudiantes WHERE activo = 1')
        total_estudiantes = cursor.fetchone()[0]
        
        # Pensiones pendientes
        cursor.execute('SELECT COUNT(*), SUM(monto_final) FROM pensiones WHERE estado = "pendiente"')
        pendientes_data = cursor.fetchone()
        pensiones_pendientes = pendientes_data[0]
        monto_pendiente = pendientes_data[1] or 0
        
        # Pensiones vencidas
        fecha_actual = date.today()
        cursor.execute('''
            SELECT COUNT(*), SUM(monto_final) 
            FROM pensiones 
            WHERE estado = 'pendiente' AND fecha_vencimiento < ?
        ''', (fecha_actual,))
        vencidas_data = cursor.fetchone()
        pensiones_vencidas = vencidas_data[0]
        monto_vencido = vencidas_data[1] or 0
        
        # Ingresos del mes actual
        primer_dia_mes = date.today().replace(day=1)
        cursor.execute('''
            SELECT COUNT(*), SUM(monto_pagado)
            FROM pagos
            WHERE DATE(fecha_pago) >= ?
        ''', (primer_dia_mes,))
        ingresos_data = cursor.fetchone()
        pagos_mes = ingresos_data[0]
        ingresos_mes = ingresos_data[1] or 0
        
        # Alertas activas
        cursor.execute('SELECT COUNT(*) FROM alertas WHERE estado = "activa"')
        alertas_activas = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            'fecha_actualizacion': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'estudiantes_activos': total_estudiantes,
            'pensiones_pendientes': pensiones_pendientes,
            'monto_pendiente': monto_pendiente,
            'pensiones_vencidas': pensiones_vencidas,
            'monto_vencido': monto_vencido,
            'pagos_mes_actual': pagos_mes,
            'ingresos_mes_actual': ingresos_mes,
            'alertas_activas': alertas_activas
        }