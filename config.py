"""
Configuración del Sistema de Pensión de Colegio
Autor: Yovani5474
GitHub: https://github.com/Yovani5474/SistemaPension
"""

# Configuración de la base de datos
DATABASE_CONFIG = {
    'name': 'pension_colegio.db',
    'backup_enabled': True,
    'backup_interval_hours': 24
}

# Configuración de alertas
ALERTAS_CONFIG = {
    'dias_alerta_vencimiento': 5,
    'dias_mora': 30,
    'revision_automatica_minutos': 5,
    'email_enabled': False
}

# Configuración del colegio
COLEGIO_CONFIG = {
    'nombre': 'Colegio Habich',
    'direccion': 'Av. Principal 123, Lima',
    'telefono': '01-234-5678',
    'email': 'admin@colegio.edu',
    'año_academico_actual': 2025
}

# Configuración de pensiones
PENSION_CONFIG = {
    'dia_vencimiento': 15,  # Día del mes para vencimiento
    'meses_academicos': [3, 4, 5, 6, 7, 8, 9, 10, 11, 12],  # Marzo a Diciembre
    'montos_por_grado': {
        'Inicial': 300.00,
        'Primaria': 350.00,
        'Secundaria': 400.00
    }
}

# Configuración de reportes
REPORTES_CONFIG = {
    'formato_fecha': '%d/%m/%Y',
    'moneda': 'S/',
    'exportar_pdf': True,
    'exportar_excel': True
}

# Configuración de la interfaz
UI_CONFIG = {
    'tema': 'default',
    'fuente_principal': ('Arial', 10),
    'fuente_titulo': ('Arial', 14, 'bold'),
    'colores': {
        'primario': '#2E86AB',
        'secundario': '#A23B72',
        'exito': '#28A745',
        'advertencia': '#FFC107',
        'error': '#DC3545',
        'info': '#17A2B8'
    }
}

# Configuración de seguridad
SECURITY_CONFIG = {
    'backup_automatico': True,
    'log_actividades': True,
    'validar_datos': True,
    'encriptar_datos_sensibles': False
}

# Mensajes del sistema
MENSAJES = {
    'estudiante_registrado': 'Estudiante registrado exitosamente',
    'pago_registrado': 'Pago registrado correctamente',
    'pension_creada': 'Pensión creada exitosamente',
    'error_datos_invalidos': 'Los datos ingresados no son válidos',
    'error_estudiante_existe': 'Ya existe un estudiante con estos datos',
    'error_pension_existe': 'La pensión ya existe para este período',
    'alerta_vencimiento': 'Pensión próxima a vencer',
    'alerta_mora': 'Pensión en mora - Contactar apoderado',
    'confirmacion_eliminar': '¿Está seguro de eliminar este registro?'
}

# Validaciones
VALIDACIONES = {
    'dni_length': 8,
    'telefono_length': 9,
    'email_pattern': r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$',
    'nombres_min_length': 2,
    'apellidos_min_length': 2
}

# Configuración de email (si está habilitado)
EMAIL_CONFIG = {
    'smtp_server': 'smtp.gmail.com',
    'smtp_port': 587,
    'use_tls': True,
    'username': '',  # Configurar según necesidades
    'password': '',  # Configurar según necesidades
    'from_email': 'admin@colegio.edu'
}