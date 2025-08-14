# Manual de Usuario - Sistema de Pensión de Colegio

## Índice
1. [Introducción](#introducción)
2. [Instalación](#instalación)
3. [Primer Uso](#primer-uso)
4. [Gestión de Estudiantes](#gestión-de-estudiantes)
5. [Gestión de Pensiones](#gestión-de-pensiones)
6. [Sistema de Alertas](#sistema-de-alertas)
7. [Reportes](#reportes)
8. [Mantenimiento](#mantenimiento)
9. [Solución de Problemas](#solución-de-problemas)

## Introducción

El Sistema de Pensión de Colegio es una aplicación completa para la gestión de pagos de pensiones escolares. Incluye funcionalidades para:

- ✅ Registro y gestión de estudiantes
- ✅ Control de pensiones y pagos
- ✅ Sistema de alertas automáticas
- ✅ Generación de reportes
- ✅ Gestión de morosos
- ✅ Aplicación de descuentos y becas
- ✅ Respaldos automáticos

## Instalación

### Requisitos del Sistema
- Windows 10 o superior
- Python 3.8 o superior (incluido con el sistema)
- 100 MB de espacio libre en disco

### Pasos de Instalación

1. **Descargar el sistema**
   - Descomprimir todos los archivos en una carpeta

2. **Ejecutar instalador**
   ```
   python install.py
   ```

3. **Seguir las instrucciones**
   - El instalador configurará automáticamente la base de datos
   - Ingrese los datos de su colegio cuando se solicite

4. **Iniciar el sistema**
   ```
   python main.py
   ```

## Primer Uso

### Configuración Inicial

Al iniciar por primera vez:

1. **Verificar configuración del colegio**
   - Nombre del colegio
   - Año académico actual
   - Datos de contacto

2. **Registrar primeros estudiantes**
   - Use el menú "Estudiantes" → "Registrar Estudiante"
   - Complete todos los campos obligatorios (marcados con *)

3. **Generar pensiones iniciales**
   - Use "Estudiantes" → "Generar Pensiones Masivas"
   - Seleccione el año y mes académico

## Gestión de Estudiantes

### Registrar Nuevo Estudiante

1. **Acceder al formulario**
   - Menú: Estudiantes → Registrar Estudiante

2. **Campos obligatorios** (marcados con *)
   - Nombres
   - Apellidos  
   - Grado
   - Nombre del apoderado
   - Teléfono del apoderado

3. **Campos opcionales**
   - Sección
   - DNI del estudiante
   - Teléfono del estudiante
   - Email del estudiante
   - Dirección
   - Email del apoderado

4. **Validaciones automáticas**
   - DNI: 8 dígitos
   - Teléfono: 9 dígitos, inicia con 9
   - Email: formato válido

### Buscar Estudiantes

1. **Criterios de búsqueda**
   - Por código de estudiante
   - Por nombre o apellido
   - Por grado
   - Por DNI

2. **Acciones disponibles**
   - Ver detalles del estudiante
   - Editar información
   - Ver historial de pagos
   - Desactivar estudiante

## Gestión de Pensiones

### Conceptos de Pago

El sistema maneja diferentes tipos de conceptos:

- **Pensión Mensual**: Pago regular mensual
- **Matrícula**: Pago anual de matrícula
- **Materiales**: Libros y útiles escolares
- **Seguro**: Seguro estudiantil
- **Otros**: Conceptos adicionales

### Registro de Pagos

1. **Acceder al registro**
   - Menú: Pensiones → Registrar Pago

2. **Información requerida**
   - Estudiante (buscar por código o nombre)
   - Concepto de pago
   - Monto pagado
   - Método de pago (efectivo, tarjeta, transferencia)
   - Número de recibo (opcional)
   - Observaciones (opcional)

3. **Validaciones**
   - El monto debe cubrir la pensión completa
   - No se puede pagar una pensión ya pagada
   - Se genera recibo automáticamente

### Aplicar Descuentos

1. **Tipos de descuentos**
   - Beca completa
   - Beca parcial
   - Descuento por hermanos
   - Descuento especial

2. **Proceso**
   - Seleccionar la pensión
   - Ingresar monto del descuento
   - Especificar motivo
   - Confirmar aplicación

## Sistema de Alertas

### Tipos de Alertas

1. **Alertas de Vencimiento**
   - Se generan 5 días antes del vencimiento
   - Prioridad media o alta según proximidad

2. **Alertas de Mora**
   - Se generan cuando una pensión está vencida
   - Prioridad alta después de 30 días

3. **Alertas Personalizadas**
   - Creadas manualmente por el usuario
   - Para seguimiento especial

### Gestión de Alertas

1. **Ver alertas activas**
   - Panel principal muestra resumen
   - Menú: Alertas → Ver Alertas

2. **Acciones disponibles**
   - Marcar como leída
   - Archivar alerta
   - Crear alerta personalizada

3. **Revisión automática**
   - El sistema revisa cada 5 minutos
   - Genera alertas automáticamente
   - Actualiza estados de pensiones

## Reportes

### Tipos de Reportes Disponibles

1. **Reporte de Pagos**
   - Pagos por período
   - Detalle por método de pago
   - Totales y estadísticas

2. **Reporte de Morosos**
   - Estudiantes con pagos vencidos
   - Monto total de deuda
   - Datos de contacto de apoderados

3. **Ingresos Mensuales**
   - Ingresos por mes
   - Comparativo anual
   - Gráficos de tendencias

4. **Reporte por Grados**
   - Estudiantes por grado
   - Estadísticas de pagos
   - Análisis de morosidad

### Generar Reportes

1. **Seleccionar tipo de reporte**
2. **Configurar parámetros**
   - Fechas de inicio y fin
   - Filtros específicos
   - Formato de salida

3. **Exportar resultados**
   - PDF para impresión
   - Excel para análisis
   - CSV para importar a otros sistemas

## Mantenimiento

### Respaldos Automáticos

1. **Configuración**
   - Respaldos diarios automáticos
   - Almacenados en carpeta "backups"
   - Conserva últimos 30 respaldos

2. **Respaldo manual**
   - Crear respaldo antes de cambios importantes
   - Usar utilidades del sistema

### Limpieza del Sistema

1. **Archivos temporales**
   - Se limpian automáticamente
   - Archivos mayores a 7 días

2. **Logs del sistema**
   - Registran todas las actividades
   - Útiles para auditoría y diagnóstico

### Actualización de Datos

1. **Actualizar año académico**
   - Al inicio de cada año escolar
   - Generar nuevas pensiones

2. **Actualizar montos**
   - Modificar conceptos de pago
   - Aplicar aumentos anuales

## Solución de Problemas

### Problemas Comunes

1. **Error al iniciar la aplicación**
   - Verificar que Python esté instalado
   - Ejecutar como administrador
   - Revisar logs de error

2. **Base de datos corrupta**
   - Restaurar desde respaldo más reciente
   - Contactar soporte técnico

3. **Alertas no funcionan**
   - Verificar configuración de fechas
   - Ejecutar revisión manual
   - Reiniciar aplicación

4. **Reportes no se generan**
   - Verificar permisos de escritura
   - Comprobar espacio en disco
   - Revisar filtros aplicados

### Mensajes de Error Frecuentes

| Error | Causa | Solución |
|-------|-------|----------|
| "Estudiante ya existe" | DNI duplicado | Verificar datos del estudiante |
| "Pensión ya pagada" | Intento de pago duplicado | Revisar historial de pagos |
| "Datos inválidos" | Campos mal completados | Verificar formato de datos |
| "Error de conexión BD" | Problema con base de datos | Reiniciar aplicación |

### Contacto de Soporte

Para problemas técnicos o consultas:

- **Email**: soporte@sistemapension.com
- **Teléfono**: 01-234-5678
- **Horario**: Lunes a Viernes, 8:00 AM - 6:00 PM

### Actualizaciones

- Verificar actualizaciones mensualmente
- Descargar desde el sitio oficial
- Crear respaldo antes de actualizar
- Seguir instrucciones de instalación

---

## Notas Importantes

⚠️ **Respaldos**: Siempre mantenga respaldos actualizados de su base de datos.

⚠️ **Seguridad**: No comparta credenciales de acceso con personal no autorizado.

⚠️ **Datos**: Verifique siempre los datos antes de confirmar operaciones importantes.

⚠️ **Soporte**: Contacte soporte técnico ante cualquier duda o problema.

---

*Manual de Usuario v1.0 - Sistema de Pensión de Colegio*