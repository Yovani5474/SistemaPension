# Sistema de Pensión - Colegio Habich

Sistema completo para gestión de pensiones escolares con alertas automáticas y reportes.

## 🚀 Características

- ✅ Gestión completa de estudiantes y apoderados
- ✅ Control de pensiones y pagos automáticos
- ✅ Sistema de alertas inteligente (vencimientos y mora)
- ✅ Reportes detallados y exportación a CSV
- ✅ Aplicación de descuentos y becas
- ✅ Dashboard en tiempo real
- ✅ Respaldos automáticos de base de datos
- ✅ Historial completo de pagos

## 🛠️ Tecnologías

- **Python 3.8+** - Lenguaje principal
- **SQLite** - Base de datos integrada
- **Tkinter** - Interfaz gráfica nativa
- **Threading** - Sistema de alertas en tiempo real
- **CSV Export** - Exportación de reportes

## 📋 Requisitos del Sistema

### Windows
- Windows 10 o superior
- Python 3.8 o superior
- 100 MB de espacio libre en disco

### Linux/macOS
- Python 3.8 o superior
- Tkinter (generalmente incluido con Python)
- 100 MB de espacio libre en disco

## 🔧 Instalación Completa

### 1. Verificar Python
```bash
# Verificar versión de Python
python --version
# o
python3 --version

# Debe mostrar Python 3.8 o superior
```

### 2. Instalar Python (si no está instalado)

#### En Ubuntu/Debian:
```bash
sudo apt update
sudo apt install python3 python3-pip python3-tk
```

#### En CentOS/RHEL/Fedora:
```bash
sudo yum install python3 python3-pip tkinter
# o en versiones más nuevas:
sudo dnf install python3 python3-pip python3-tkinter
```

#### En macOS:
```bash
# Con Homebrew
brew install python-tk

# O descargar desde python.org
```

#### En Windows:
```bash
# Descargar desde https://python.org
# Asegurarse de marcar "Add Python to PATH"
# Tkinter viene incluido por defecto
```

### 3. Clonar o Descargar el Proyecto
```bash
# Si tienes git
git clone <url-del-repositorio>
cd SistemaPension

# O descargar ZIP y extraer
```

### 4. Verificar Dependencias
```bash
# El sistema usa solo librerías estándar de Python
python -c "import tkinter, sqlite3, datetime, threading, time, smtplib, email; print('✅ Todas las dependencias están disponibles')"
```

### 5. Ejecutar Instalador
```bash
# Ejecutar el instalador automático
python install.py

# Seguir las instrucciones en pantalla
# El instalador creará:
# - Base de datos SQLite
# - Directorios necesarios (backups, reportes, logs, exports)
# - Configuración inicial
# - Datos de ejemplo (opcional)
```

### 6. Iniciar el Sistema
```bash
# Ejecutar la aplicación principal
python main.py
```

## 🚀 Inicio Rápido

### Instalación en Una Línea (Linux/macOS):
```bash
# Instalar Python y dependencias, luego ejecutar
sudo apt install python3 python3-tk && python3 install.py && python3 main.py
```

### Instalación en Windows (PowerShell):
```powershell
# Verificar Python y ejecutar
python --version; python install.py; python main.py
```

## 📁 Estructura del Proyecto

```
SistemaPension/
├── main.py              # Aplicación principal
├── database.py          # Gestión de base de datos
├── estudiantes.py       # Gestión de estudiantes
├── pensiones.py         # Control de pensiones
├── alertas.py           # Sistema de alertas
├── reportes.py          # Generación de reportes
├── utils.py             # Utilidades auxiliares
├── config.py            # Configuración del sistema
├── install.py           # Instalador automático
├── requirements.txt     # Dependencias (vacío - usa librerías estándar)
├── README.md            # Este archivo
├── MANUAL_USUARIO.md    # Manual completo del usuario
├── backups/             # Respaldos automáticos
├── reportes/            # Reportes generados
├── logs/                # Archivos de registro
└── exports/             # Exportaciones de datos
```

## 🎯 Primeros Pasos

1. **Ejecutar instalador**: `python install.py`
2. **Iniciar aplicación**: `python main.py`
3. **Registrar estudiantes**: Menú Estudiantes → Registrar Estudiante
4. **Generar pensiones**: Menú Estudiantes → Generar Pensiones Masivas
5. **Registrar pagos**: Menú Pensiones → Registrar Pago
6. **Ver reportes**: Menú Reportes → Reporte de Morosos

## 🔍 Solución de Problemas

### Error: "No module named 'tkinter'"
```bash
# Ubuntu/Debian
sudo apt install python3-tk

# CentOS/RHEL
sudo yum install tkinter

# macOS
brew install python-tk
```

### Error: "Permission denied"
```bash
# Dar permisos de ejecución
chmod +x install.py main.py

# O ejecutar con python explícitamente
python3 install.py
python3 main.py
```

### Error: "Database locked"
```bash
# Cerrar todas las instancias de la aplicación
# Reiniciar el sistema si es necesario
# Restaurar desde backup si persiste
```

## 📊 Funcionalidades Principales

### 👥 Gestión de Estudiantes
- Registro completo con validaciones
- Búsqueda avanzada por múltiples criterios
- Historial de pagos por estudiante
- Gestión de datos de apoderados

### 💰 Control de Pensiones
- Generación automática de pensiones mensuales
- Registro de pagos con múltiples métodos
- Aplicación de descuentos y becas
- Control de estados (pendiente/pagado/vencido)

### 🚨 Sistema de Alertas
- Alertas automáticas de vencimiento (5 días antes)
- Notificaciones de mora (pagos vencidos)
- Revisión automática cada 5 minutos
- Prioridades: alta, media, baja

### 📈 Reportes y Estadísticas
- Dashboard en tiempo real
- Reporte de morosos con exportación
- Análisis de ingresos mensuales
- Estadísticas por grado y período

## 🔒 Seguridad y Respaldos

- **Respaldos automáticos** de la base de datos
- **Validación de datos** en tiempo real
- **Logs del sistema** para auditoría
- **Control de acceso** por usuario

## 📞 Soporte

Para problemas técnicos o consultas:
- **Revisar**: `MANUAL_USUARIO.md` para guía completa
- **Issues**: [GitHub Issues](https://github.com/Yovani5474/SistemaPension/issues)
- **Logs**: Revisar archivos en carpeta `logs/`
- **Respaldos**: Disponibles en carpeta `backups/`

## 👨‍💻 Autor

**Yovani5474**
- GitHub: [@Yovani5474](https://github.com/Yovani5474)
- Repositorio: [SistemaPension](https://github.com/Yovani5474/SistemaPension)

## 📝 Licencia

Este proyecto está bajo la Licencia MIT - ver el archivo [LICENSE](LICENSE) para más detalles.

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Para cambios importantes:
1. Fork el repositorio
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## ⭐ Dale una estrella

Si este proyecto te fue útil, ¡dale una estrella en GitHub! ⭐

---

**¡El sistema está listo para usar!** 🎉

Ejecuta `python install.py` seguido de `python main.py` para comenzar.

**Desarrollado con ❤️ por [Yovani5474](https://github.com/Yovani5474)**