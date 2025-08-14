"""
Utilidades y funciones auxiliares para el Sistema de Pensión de Colegio
Autor: Yovani5474
GitHub: https://github.com/Yovani5474/SistemaPension
"""

import os
import shutil
import sqlite3
from datetime import datetime, date, timedelta
import re
import json

class BackupManager:
    """Gestor de respaldos de la base de datos"""
    
    def __init__(self, db_path="pension_colegio.db", backup_dir="backups"):
        self.db_path = db_path
        self.backup_dir = backup_dir
        
        # Crear directorio de backups si no existe
        if not os.path.exists(backup_dir):
            os.makedirs(backup_dir)
    
    def crear_backup(self):
        """Crea un respaldo de la base de datos"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_filename = f"backup_{timestamp}.db"
            backup_path = os.path.join(self.backup_dir, backup_filename)
            
            shutil.copy2(self.db_path, backup_path)
            
            return True, f"Backup creado: {backup_filename}"
            
        except Exception as e:
            return False, f"Error al crear backup: {str(e)}"
    
    def listar_backups(self):
        """Lista todos los backups disponibles"""
        try:
            backups = []
            for filename in os.listdir(self.backup_dir):
                if filename.startswith("backup_") and filename.endswith(".db"):
                    filepath = os.path.join(self.backup_dir, filename)
                    stat = os.stat(filepath)
                    
                    backups.append({
                        'filename': filename,
                        'size': stat.st_size,
                        'created': datetime.fromtimestamp(stat.st_ctime),
                        'path': filepath
                    })
            
            # Ordenar por fecha de creación (más reciente primero)
            backups.sort(key=lambda x: x['created'], reverse=True)
            
            return backups
            
        except Exception as e:
            print(f"Error al listar backups: {str(e)}")
            return []
    
    def restaurar_backup(self, backup_filename):
        """Restaura la base de datos desde un backup"""
        try:
            backup_path = os.path.join(self.backup_dir, backup_filename)
            
            if not os.path.exists(backup_path):
                return False, "El archivo de backup no existe"
            
            # Crear backup del archivo actual antes de restaurar
            self.crear_backup()
            
            # Restaurar
            shutil.copy2(backup_path, self.db_path)
            
            return True, f"Base de datos restaurada desde: {backup_filename}"
            
        except Exception as e:
            return False, f"Error al restaurar backup: {str(e)}"

class Validator:
    """Validador de datos"""
    
    @staticmethod
    def validar_dni(dni):
        """Valida formato de DNI peruano"""
        if not dni:
            return True  # DNI es opcional
        
        # Debe tener exactamente 8 dígitos
        return len(dni) == 8 and dni.isdigit()
    
    @staticmethod
    def validar_telefono(telefono):
        """Valida formato de teléfono"""
        if not telefono:
            return True  # Teléfono es opcional
        
        # Debe tener 9 dígitos y empezar con 9
        return len(telefono) == 9 and telefono.isdigit() and telefono.startswith('9')
    
    @staticmethod
    def validar_email(email):
        """Valida formato de email"""
        if not email:
            return True  # Email es opcional
        
        patron = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(patron, email) is not None
    
    @staticmethod
    def validar_nombres(nombres):
        """Valida nombres"""
        if not nombres or len(nombres.strip()) < 2:
            return False
        
        # Solo letras, espacios y algunos caracteres especiales
        patron = r'^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s]+$'
        return re.match(patron, nombres.strip()) is not None
    
    @staticmethod
    def validar_monto(monto):
        """Valida que el monto sea un número positivo"""
        try:
            valor = float(monto)
            return valor > 0
        except (ValueError, TypeError):
            return False

class DateUtils:
    """Utilidades para manejo de fechas"""
    
    @staticmethod
    def obtener_nombre_mes(numero_mes):
        """Obtiene el nombre del mes en español"""
        meses = {
            1: 'Enero', 2: 'Febrero', 3: 'Marzo', 4: 'Abril',
            5: 'Mayo', 6: 'Junio', 7: 'Julio', 8: 'Agosto',
            9: 'Septiembre', 10: 'Octubre', 11: 'Noviembre', 12: 'Diciembre'
        }
        return meses.get(numero_mes, 'Mes inválido')
    
    @staticmethod
    def calcular_dias_diferencia(fecha1, fecha2):
        """Calcula la diferencia en días entre dos fechas"""
        if isinstance(fecha1, str):
            fecha1 = datetime.strptime(fecha1, '%Y-%m-%d').date()
        if isinstance(fecha2, str):
            fecha2 = datetime.strptime(fecha2, '%Y-%m-%d').date()
        
        return (fecha2 - fecha1).days
    
    @staticmethod
    def obtener_fecha_vencimiento(año, mes, dia=15):
        """Obtiene la fecha de vencimiento para una pensión"""
        try:
            return date(año, mes, dia)
        except ValueError:
            # Si el día no existe en el mes, usar el último día del mes
            import calendar
            ultimo_dia = calendar.monthrange(año, mes)[1]
            return date(año, mes, min(dia, ultimo_dia))
    
    @staticmethod
    def es_fecha_valida(fecha_str, formato='%Y-%m-%d'):
        """Verifica si una cadena es una fecha válida"""
        try:
            datetime.strptime(fecha_str, formato)
            return True
        except ValueError:
            return False

class FormatUtils:
    """Utilidades para formateo de datos"""
    
    @staticmethod
    def formatear_monto(monto, moneda='S/'):
        """Formatea un monto con la moneda especificada"""
        try:
            return f"{moneda} {float(monto):,.2f}"
        except (ValueError, TypeError):
            return f"{moneda} 0.00"
    
    @staticmethod
    def formatear_fecha(fecha, formato='%d/%m/%Y'):
        """Formatea una fecha"""
        if isinstance(fecha, str):
            try:
                fecha = datetime.strptime(fecha, '%Y-%m-%d').date()
            except ValueError:
                return fecha
        
        if isinstance(fecha, (date, datetime)):
            return fecha.strftime(formato)
        
        return str(fecha)
    
    @staticmethod
    def formatear_telefono(telefono):
        """Formatea un número de teléfono"""
        if not telefono:
            return ""
        
        # Formato: 999 999 999
        if len(telefono) == 9:
            return f"{telefono[:3]} {telefono[3:6]} {telefono[6:]}"
        
        return telefono
    
    @staticmethod
    def limpiar_texto(texto):
        """Limpia y normaliza texto"""
        if not texto:
            return ""
        
        # Eliminar espacios extra y convertir a título
        return ' '.join(texto.strip().split()).title()

class ExportUtils:
    """Utilidades para exportación de datos"""
    
    @staticmethod
    def exportar_a_csv(datos, headers, filename):
        """Exporta datos a archivo CSV"""
        try:
            import csv
            
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(headers)
                writer.writerows(datos)
            
            return True, f"Datos exportados a: {filename}"
            
        except Exception as e:
            return False, f"Error al exportar CSV: {str(e)}"
    
    @staticmethod
    def exportar_a_json(datos, filename):
        """Exporta datos a archivo JSON"""
        try:
            with open(filename, 'w', encoding='utf-8') as jsonfile:
                json.dump(datos, jsonfile, indent=2, ensure_ascii=False, default=str)
            
            return True, f"Datos exportados a: {filename}"
            
        except Exception as e:
            return False, f"Error al exportar JSON: {str(e)}"

class LogManager:
    """Gestor de logs del sistema"""
    
    def __init__(self, log_dir="logs"):
        self.log_dir = log_dir
        
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
    
    def escribir_log(self, mensaje, nivel='INFO', modulo='SISTEMA'):
        """Escribe un mensaje en el log"""
        try:
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            log_filename = f"sistema_{datetime.now().strftime('%Y%m%d')}.log"
            log_path = os.path.join(self.log_dir, log_filename)
            
            log_entry = f"[{timestamp}] [{nivel}] [{modulo}] {mensaje}\n"
            
            with open(log_path, 'a', encoding='utf-8') as logfile:
                logfile.write(log_entry)
            
            return True
            
        except Exception as e:
            print(f"Error al escribir log: {str(e)}")
            return False
    
    def log_info(self, mensaje, modulo='SISTEMA'):
        """Registra mensaje informativo"""
        return self.escribir_log(mensaje, 'INFO', modulo)
    
    def log_warning(self, mensaje, modulo='SISTEMA'):
        """Registra mensaje de advertencia"""
        return self.escribir_log(mensaje, 'WARNING', modulo)
    
    def log_error(self, mensaje, modulo='SISTEMA'):
        """Registra mensaje de error"""
        return self.escribir_log(mensaje, 'ERROR', modulo)

class SystemUtils:
    """Utilidades generales del sistema"""
    
    @staticmethod
    def obtener_info_sistema():
        """Obtiene información del sistema"""
        import platform
        
        return {
            'sistema': platform.system(),
            'version': platform.version(),
            'arquitectura': platform.architecture()[0],
            'procesador': platform.processor(),
            'python_version': platform.python_version(),
            'fecha_actual': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
    
    @staticmethod
    def verificar_espacio_disco(path='.', min_mb=100):
        """Verifica que haya suficiente espacio en disco"""
        try:
            stat = shutil.disk_usage(path)
            free_mb = stat.free / (1024 * 1024)
            return free_mb >= min_mb, free_mb
        except Exception:
            return False, 0
    
    @staticmethod
    def limpiar_archivos_temporales(temp_dir='temp', dias_antiguedad=7):
        """Limpia archivos temporales antiguos"""
        if not os.path.exists(temp_dir):
            return 0
        
        archivos_eliminados = 0
        fecha_limite = datetime.now() - timedelta(days=dias_antiguedad)
        
        try:
            for filename in os.listdir(temp_dir):
                filepath = os.path.join(temp_dir, filename)
                
                if os.path.isfile(filepath):
                    fecha_modificacion = datetime.fromtimestamp(os.path.getmtime(filepath))
                    
                    if fecha_modificacion < fecha_limite:
                        os.remove(filepath)
                        archivos_eliminados += 1
            
            return archivos_eliminados
            
        except Exception as e:
            print(f"Error al limpiar archivos temporales: {str(e)}")
            return 0