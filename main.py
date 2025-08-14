import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, date
import threading
import time

from database import DatabaseManager
from estudiantes import EstudianteManager
from pensiones import PensionManager
from alertas import AlertaManager
from reportes import ReporteManager

class SistemaPensionColegio:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Pensión - Colegio Habich")
        self.root.geometry("1200x800")
        self.root.configure(bg='#f0f0f0')
        
        # Inicializar managers
        self.db = DatabaseManager()
        self.estudiante_manager = EstudianteManager()
        self.pension_manager = PensionManager()
        self.alerta_manager = AlertaManager()
        self.reporte_manager = ReporteManager()
        
        # Variables
        self.alertas_activas = tk.StringVar()
        
        # Crear interfaz
        self.crear_menu()
        self.crear_interfaz_principal()
        
        # Iniciar hilo de alertas
        self.iniciar_sistema_alertas()
    
    def crear_menu(self):
        """Crea el menú principal"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # Menú Estudiantes
        menu_estudiantes = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Estudiantes", menu=menu_estudiantes)
        menu_estudiantes.add_command(label="Registrar Estudiante", command=self.ventana_registrar_estudiante)
        menu_estudiantes.add_command(label="Buscar Estudiantes", command=self.ventana_buscar_estudiantes)
        menu_estudiantes.add_separator()
        menu_estudiantes.add_command(label="Generar Pensiones Masivas", command=self.ventana_generar_pensiones_masivas)
        
        # Menú Pensiones
        menu_pensiones = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Pensiones", menu=menu_pensiones)
        menu_pensiones.add_command(label="Registrar Pago", command=self.ventana_registrar_pago)
        menu_pensiones.add_command(label="Pensiones Pendientes", command=self.ventana_pensiones_pendientes)
        menu_pensiones.add_command(label="Pensiones Vencidas", command=self.ventana_pensiones_vencidas)
        menu_pensiones.add_separator()
        menu_pensiones.add_command(label="Aplicar Descuento", command=self.ventana_aplicar_descuento)
        
        # Menú Reportes
        menu_reportes = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Reportes", menu=menu_reportes)
        menu_reportes.add_command(label="Reporte de Morosos", command=self.ventana_reporte_morosos)
        menu_reportes.add_command(label="Reporte de Pagos", command=self.ventana_reporte_pagos)
        menu_reportes.add_command(label="Ingresos Mensuales", command=self.ventana_ingresos_mensuales)
        menu_reportes.add_separator()
        menu_reportes.add_command(label="Dashboard Completo", command=self.ventana_dashboard_completo)
        
        # Menú Alertas
        menu_alertas = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Alertas", menu=menu_alertas)
        menu_alertas.add_command(label="Ver Alertas", command=self.ventana_ver_alertas)
        menu_alertas.add_command(label="Ejecutar Revisión", command=self.ejecutar_revision_manual)
        
        # Menú Herramientas
        menu_herramientas = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Herramientas", menu=menu_herramientas)
        menu_herramientas.add_command(label="Backup Base de Datos", command=self.crear_backup)
        menu_herramientas.add_command(label="Configuración", command=self.ventana_configuracion)
    
    def crear_interfaz_principal(self):
        """Crea la interfaz principal con dashboard"""
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Título
        titulo = ttk.Label(main_frame, text="Sistema de Pensión - Colegio Habich", 
                          font=('Arial', 16, 'bold'))
        titulo.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Panel de alertas
        self.crear_panel_alertas(main_frame)
        
        # Dashboard
        self.crear_dashboard(main_frame)
        
        # Configurar grid
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
    
    def crear_panel_alertas(self, parent):
        """Crea el panel de alertas"""
        alert_frame = ttk.LabelFrame(parent, text="Alertas del Sistema", padding="10")
        alert_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        
        self.label_alertas = ttk.Label(alert_frame, textvariable=self.alertas_activas, 
                                      font=('Arial', 10, 'bold'), foreground='red')
        self.label_alertas.grid(row=0, column=0, sticky=tk.W)
        
        btn_ver_alertas = ttk.Button(alert_frame, text="Ver Alertas", 
                                    command=self.ventana_ver_alertas)
        btn_ver_alertas.grid(row=0, column=1, padx=(20, 0))
        
        alert_frame.columnconfigure(0, weight=1)
    
    def crear_dashboard(self, parent):
        """Crea el dashboard"""
        dashboard_frame = ttk.LabelFrame(parent, text="Dashboard", padding="10")
        dashboard_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.actualizar_dashboard(dashboard_frame)
        
        btn_actualizar = ttk.Button(dashboard_frame, text="Actualizar", 
                                   command=lambda: self.actualizar_dashboard(dashboard_frame))
        btn_actualizar.grid(row=3, column=0, columnspan=4, pady=(10, 0))
        
        parent.rowconfigure(2, weight=1)
    
    def actualizar_dashboard(self, dashboard_frame):
        """Actualiza los datos del dashboard"""
        try:
            datos = self.reporte_manager.dashboard_resumen()
            
            # Limpiar labels existentes
            for widget in dashboard_frame.winfo_children():
                if isinstance(widget, ttk.Label) and widget != dashboard_frame.winfo_children()[0]:
                    widget.destroy()
            
            # Mostrar datos
            ttk.Label(dashboard_frame, text=f"Estudiantes Activos: {datos['estudiantes_activos']}").grid(row=0, column=0, sticky=tk.W)
            ttk.Label(dashboard_frame, text=f"Pensiones Pendientes: {datos['pensiones_pendientes']}").grid(row=0, column=1, sticky=tk.W)
            ttk.Label(dashboard_frame, text=f"Pensiones Vencidas: {datos['pensiones_vencidas']}", foreground='red').grid(row=1, column=0, sticky=tk.W)
            ttk.Label(dashboard_frame, text=f"Ingresos del Mes: S/ {datos['ingresos_mes_actual']:.2f}", foreground='green').grid(row=1, column=1, sticky=tk.W)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al actualizar dashboard: {str(e)}")
    
    def iniciar_sistema_alertas(self):
        """Inicia el sistema de alertas"""
        def revisar_alertas():
            while True:
                try:
                    self.alerta_manager.ejecutar_revision_automatica()
                    alertas = self.alerta_manager.obtener_alertas_activas()
                    
                    if alertas:
                        mensaje = f"⚠️ {len(alertas)} alertas activas"
                    else:
                        mensaje = "✅ No hay alertas activas"
                    
                    self.alertas_activas.set(mensaje)
                    
                except Exception as e:
                    print(f"Error en sistema de alertas: {e}")
                
                time.sleep(300)  # 5 minutos
        
        hilo_alertas = threading.Thread(target=revisar_alertas, daemon=True)
        hilo_alertas.start()
    
    def ventana_registrar_estudiante(self):
        """Ventana para registrar estudiante"""
        ventana = tk.Toplevel(self.root)
        ventana.title("Registrar Estudiante")
        ventana.geometry("500x600")
        
        main_frame = ttk.Frame(ventana, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Campos
        campos = [
            ("Nombres*:", "nombres"),
            ("Apellidos*:", "apellidos"),
            ("Grado*:", "grado"),
            ("Nombre del Apoderado*:", "nombre_apoderado"),
            ("Teléfono del Apoderado*:", "telefono_apoderado")
        ]
        
        entries = {}
        
        for i, (label, key) in enumerate(campos):
            ttk.Label(main_frame, text=label).grid(row=i, column=0, sticky=tk.W, pady=5)
            entry = ttk.Entry(main_frame, width=40)
            entry.grid(row=i, column=1, sticky=tk.W, pady=5, padx=(10, 0))
            entries[key] = entry
        
        def guardar():
            datos = {key: entry.get().strip() for key, entry in entries.items()}
            exito, mensaje = self.estudiante_manager.agregar_estudiante(datos)
            
            if exito:
                messagebox.showinfo("Éxito", mensaje)
                ventana.destroy()
            else:
                messagebox.showerror("Error", mensaje)
        
        ttk.Button(main_frame, text="Guardar", command=guardar).grid(row=len(campos), column=0, pady=20)
        ttk.Button(main_frame, text="Cancelar", command=ventana.destroy).grid(row=len(campos), column=1, pady=20)
    
    def ventana_ver_alertas(self):
        """Ventana para ver alertas"""
        ventana = tk.Toplevel(self.root)
        ventana.title("Alertas del Sistema")
        ventana.geometry("800x600")
        
        main_frame = ttk.Frame(ventana, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Treeview
        columns = ('Tipo', 'Título', 'Estudiante', 'Fecha')
        tree = ttk.Treeview(main_frame, columns=columns, show='headings')
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150)
        
        # Cargar alertas
        alertas = self.alerta_manager.obtener_alertas_activas()
        
        for alerta in alertas:
            estudiante = f"{alerta[11]} {alerta[12]}" if alerta[11] else "N/A"
            fecha = alerta[6][:10] if alerta[6] else "N/A"
            
            tree.insert('', tk.END, values=(alerta[2], alerta[3], estudiante, fecha))
        
        tree.pack(fill=tk.BOTH, expand=True)
        
        ttk.Button(main_frame, text="Cerrar", command=ventana.destroy).pack(pady=10)
    
    def ventana_buscar_estudiantes(self):
        """Ventana para buscar estudiantes"""
        ventana = tk.Toplevel(self.root)
        ventana.title("Buscar Estudiantes")
        ventana.geometry("1000x700")
        
        main_frame = ttk.Frame(ventana, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Frame de búsqueda
        search_frame = ttk.LabelFrame(main_frame, text="Buscar Estudiante", padding="10")
        search_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(search_frame, text="Buscar por:").grid(row=0, column=0, sticky=tk.W)
        criterio_var = tk.StringVar(value="nombre")
        criterio_combo = ttk.Combobox(search_frame, textvariable=criterio_var, 
                                     values=["nombre", "codigo", "grado", "dni"])
        criterio_combo.grid(row=0, column=1, padx=5)
        
        ttk.Label(search_frame, text="Valor:").grid(row=0, column=2, padx=(10, 0))
        valor_entry = ttk.Entry(search_frame, width=20)
        valor_entry.grid(row=0, column=3, padx=5)
        
        # Treeview para resultados
        columns = ('Código', 'Nombres', 'Apellidos', 'Grado', 'Apoderado', 'Teléfono')
        tree = ttk.Treeview(main_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        
        scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        def buscar():
            # Limpiar resultados anteriores
            for item in tree.get_children():
                tree.delete(item)
            
            criterio = criterio_var.get()
            valor = valor_entry.get().strip()
            
            estudiantes = self.estudiante_manager.buscar_estudiantes(criterio, valor)
            
            for estudiante in estudiantes:
                tree.insert('', tk.END, values=(
                    estudiante[1],  # codigo
                    estudiante[2],  # nombres
                    estudiante[3],  # apellidos
                    estudiante[4],  # grado
                    estudiante[11], # apoderado
                    estudiante[12]  # telefono_apoderado
                ))
        
        def ver_detalle():
            seleccion = tree.selection()
            if seleccion:
                item = tree.item(seleccion[0])
                codigo = item['values'][0]
                self.ventana_detalle_estudiante(codigo)
        
        ttk.Button(search_frame, text="Buscar", command=buscar).grid(row=0, column=4, padx=10)
        ttk.Button(search_frame, text="Ver Todos", command=lambda: (valor_entry.delete(0, tk.END), buscar())).grid(row=0, column=5, padx=5)
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(btn_frame, text="Ver Detalle", command=ver_detalle).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Cerrar", command=ventana.destroy).pack(side=tk.RIGHT, padx=5)
        
        # Cargar todos los estudiantes al inicio
        buscar()
    
    def ventana_detalle_estudiante(self, codigo_estudiante):
        """Ventana con detalles del estudiante"""
        ventana = tk.Toplevel(self.root)
        ventana.title(f"Detalle Estudiante - {codigo_estudiante}")
        ventana.geometry("800x600")
        
        main_frame = ttk.Frame(ventana, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Buscar estudiante por código
        estudiantes = self.estudiante_manager.buscar_estudiantes("codigo", codigo_estudiante)
        if not estudiantes:
            messagebox.showerror("Error", "Estudiante no encontrado")
            ventana.destroy()
            return
        
        estudiante = estudiantes[0]
        
        # Información del estudiante
        info_frame = ttk.LabelFrame(main_frame, text="Información del Estudiante", padding="10")
        info_frame.pack(fill=tk.X, pady=(0, 10))
        
        info_data = [
            ("Código:", estudiante[1]),
            ("Nombres:", estudiante[2]),
            ("Apellidos:", estudiante[3]),
            ("Grado:", estudiante[4]),
            ("DNI:", estudiante[6] or "No registrado"),
            ("Teléfono:", estudiante[7] or "No registrado"),
            ("Apoderado:", estudiante[11]),
            ("Tel. Apoderado:", estudiante[12])
        ]
        
        for i, (label, valor) in enumerate(info_data):
            row = i // 2
            col = (i % 2) * 2
            ttk.Label(info_frame, text=label, font=('Arial', 9, 'bold')).grid(row=row, column=col, sticky=tk.W, padx=5, pady=2)
            ttk.Label(info_frame, text=str(valor)).grid(row=row, column=col+1, sticky=tk.W, padx=5, pady=2)
        
        # Historial de pensiones
        pension_frame = ttk.LabelFrame(main_frame, text="Historial de Pensiones", padding="10")
        pension_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ('Año', 'Mes', 'Concepto', 'Monto', 'Estado', 'Vencimiento')
        pension_tree = ttk.Treeview(pension_frame, columns=columns, show='headings', height=10)
        
        for col in columns:
            pension_tree.heading(col, text=col)
            pension_tree.column(col, width=100)
        
        # Cargar pensiones del estudiante
        pensiones = self.pension_manager.obtener_pensiones_estudiante(estudiante[0])
        
        for pension in pensiones:
            estado_color = 'red' if pension[9] == 'vencido' else 'green' if pension[9] == 'pagado' else 'orange'
            pension_tree.insert('', tk.END, values=(
                pension[3],  # año
                pension[4],  # mes
                pension[10], # concepto
                f"S/ {pension[7]:.2f}",  # monto_final
                pension[9],  # estado
                pension[8]   # fecha_vencimiento
            ), tags=(pension[9],))
        
        # Configurar colores
        pension_tree.tag_configure('pagado', background='#ccffcc')
        pension_tree.tag_configure('pendiente', background='#ffffcc')
        pension_tree.tag_configure('vencido', background='#ffcccc')
        
        pension_tree.pack(fill=tk.BOTH, expand=True)
        
        ttk.Button(main_frame, text="Cerrar", command=ventana.destroy).pack(pady=10)
    
    def ventana_registrar_pago(self):
        """Ventana para registrar pagos"""
        ventana = tk.Toplevel(self.root)
        ventana.title("Registrar Pago")
        ventana.geometry("600x500")
        
        main_frame = ttk.Frame(ventana, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Buscar estudiante
        ttk.Label(main_frame, text="Buscar Estudiante:", font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky=tk.W, pady=5)
        
        search_frame = ttk.Frame(main_frame)
        search_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Label(search_frame, text="Código o Nombre:").grid(row=0, column=0, sticky=tk.W)
        buscar_entry = ttk.Entry(search_frame, width=30)
        buscar_entry.grid(row=0, column=1, padx=5)
        
        estudiante_var = tk.StringVar()
        estudiante_combo = ttk.Combobox(search_frame, textvariable=estudiante_var, width=40, state="readonly")
        estudiante_combo.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        def buscar_estudiante():
            valor = buscar_entry.get().strip()
            if valor:
                # Buscar por código primero, luego por nombre
                estudiantes = self.estudiante_manager.buscar_estudiantes("codigo", valor)
                if not estudiantes:
                    estudiantes = self.estudiante_manager.buscar_estudiantes("nombre", valor)
                
                opciones = []
                for est in estudiantes:
                    opciones.append(f"{est[1]} - {est[2]} {est[3]} ({est[4]})")
                
                estudiante_combo['values'] = opciones
                if opciones:
                    estudiante_combo.current(0)
        
        ttk.Button(search_frame, text="Buscar", command=buscar_estudiante).grid(row=0, column=2, padx=5)
        
        # Pensiones pendientes
        ttk.Label(main_frame, text="Pensiones Pendientes:", font=('Arial', 10, 'bold')).grid(row=2, column=0, sticky=tk.W, pady=(20, 5))
        
        pension_var = tk.StringVar()
        pension_combo = ttk.Combobox(main_frame, textvariable=pension_var, width=50, state="readonly")
        pension_combo.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        def cargar_pensiones():
            if estudiante_var.get():
                codigo = estudiante_var.get().split(' - ')[0]
                estudiantes = self.estudiante_manager.buscar_estudiantes("codigo", codigo)
                if estudiantes:
                    estudiante_id = estudiantes[0][0]
                    pensiones = self.pension_manager.obtener_pensiones_estudiante(estudiante_id)
                    
                    opciones_pension = []
                    for pension in pensiones:
                        if pension[9] == 'pendiente':  # Solo pendientes
                            opciones_pension.append(f"{pension[0]} - {pension[10]} {pension[3]}/{pension[4]} - S/ {pension[7]:.2f}")
                    
                    pension_combo['values'] = opciones_pension
                    if opciones_pension:
                        pension_combo.current(0)
        
        estudiante_combo.bind('<<ComboboxSelected>>', lambda e: cargar_pensiones())
        
        # Datos del pago
        ttk.Label(main_frame, text="Datos del Pago:", font=('Arial', 10, 'bold')).grid(row=4, column=0, sticky=tk.W, pady=(20, 5))
        
        ttk.Label(main_frame, text="Monto Pagado:").grid(row=5, column=0, sticky=tk.W, pady=2)
        monto_entry = ttk.Entry(main_frame, width=20)
        monto_entry.grid(row=5, column=1, sticky=tk.W, pady=2, padx=(10, 0))
        
        ttk.Label(main_frame, text="Método de Pago:").grid(row=6, column=0, sticky=tk.W, pady=2)
        metodo_var = tk.StringVar(value="efectivo")
        metodo_combo = ttk.Combobox(main_frame, textvariable=metodo_var, 
                                   values=["efectivo", "tarjeta", "transferencia"], state="readonly")
        metodo_combo.grid(row=6, column=1, sticky=tk.W, pady=2, padx=(10, 0))
        
        ttk.Label(main_frame, text="Número de Recibo:").grid(row=7, column=0, sticky=tk.W, pady=2)
        recibo_entry = ttk.Entry(main_frame, width=20)
        recibo_entry.grid(row=7, column=1, sticky=tk.W, pady=2, padx=(10, 0))
        
        ttk.Label(main_frame, text="Observaciones:").grid(row=8, column=0, sticky=tk.W, pady=2)
        obs_text = tk.Text(main_frame, width=40, height=3)
        obs_text.grid(row=8, column=1, sticky=tk.W, pady=2, padx=(10, 0))
        
        def registrar_pago():
            if not pension_var.get():
                messagebox.showerror("Error", "Seleccione una pensión")
                return
            
            try:
                pension_id = int(pension_var.get().split(' - ')[0])
                monto = float(monto_entry.get())
                metodo = metodo_var.get()
                recibo = recibo_entry.get().strip()
                observaciones = obs_text.get(1.0, tk.END).strip()
                
                exito, mensaje = self.pension_manager.registrar_pago(
                    pension_id, monto, metodo, recibo, observaciones, "Usuario"
                )
                
                if exito:
                    messagebox.showinfo("Éxito", mensaje)
                    ventana.destroy()
                    # Actualizar dashboard
                    self.actualizar_dashboard(self.root.winfo_children()[0].winfo_children()[2])
                else:
                    messagebox.showerror("Error", mensaje)
                    
            except ValueError:
                messagebox.showerror("Error", "Monto inválido")
            except Exception as e:
                messagebox.showerror("Error", f"Error al registrar pago: {str(e)}")
        
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=9, column=0, columnspan=2, pady=20)
        
        ttk.Button(btn_frame, text="Registrar Pago", command=registrar_pago).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Cancelar", command=ventana.destroy).pack(side=tk.LEFT, padx=5)
        
        main_frame.columnconfigure(1, weight=1)
    
    def ventana_pensiones_pendientes(self):
        """Ventana para ver pensiones pendientes"""
        ventana = tk.Toplevel(self.root)
        ventana.title("Pensiones Pendientes")
        ventana.geometry("1000x600")
        
        main_frame = ttk.Frame(ventana, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Treeview
        columns = ('Código', 'Estudiante', 'Grado', 'Concepto', 'Mes/Año', 'Monto', 'Vencimiento', 'Días')
        tree = ttk.Treeview(main_frame, columns=columns, show='headings', height=20)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)
        
        scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        # Cargar pensiones pendientes
        pensiones = self.pension_manager.obtener_pensiones_pendientes()
        
        for pension in pensiones:
            # Calcular días hasta vencimiento
            from datetime import datetime
            fecha_venc = datetime.strptime(pension[8], '%Y-%m-%d').date()
            dias_restantes = (fecha_venc - date.today()).days
            
            color_tag = 'vencido' if dias_restantes < 0 else 'proximo' if dias_restantes <= 5 else 'normal'
            
            tree.insert('', tk.END, values=(
                pension[13],  # codigo_estudiante
                f"{pension[11]} {pension[12]}",  # nombres apellidos
                "N/A",  # grado (necesitaríamos join adicional)
                pension[10],  # concepto
                f"{pension[4]}/{pension[3]}",  # mes/año
                f"S/ {pension[7]:.2f}",  # monto_final
                pension[8],   # fecha_vencimiento
                f"{dias_restantes} días" if dias_restantes >= 0 else f"{abs(dias_restantes)} días vencido"
            ), tags=(color_tag,))
        
        # Configurar colores
        tree.tag_configure('vencido', background='#ffcccc')
        tree.tag_configure('proximo', background='#ffffcc')
        tree.tag_configure('normal', background='white')
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Estadísticas
        stats_frame = ttk.LabelFrame(main_frame, text="Estadísticas", padding="10")
        stats_frame.pack(fill=tk.X, pady=10)
        
        total_pensiones = len(pensiones)
        total_monto = sum(pension[7] for pension in pensiones)
        vencidas = sum(1 for pension in pensiones if (datetime.strptime(pension[8], '%Y-%m-%d').date() - date.today()).days < 0)
        
        ttk.Label(stats_frame, text=f"Total Pensiones Pendientes: {total_pensiones}").grid(row=0, column=0, sticky=tk.W)
        ttk.Label(stats_frame, text=f"Monto Total: S/ {total_monto:.2f}").grid(row=0, column=1, padx=20)
        ttk.Label(stats_frame, text=f"Pensiones Vencidas: {vencidas}", foreground='red').grid(row=0, column=2, padx=20)
        
        ttk.Button(main_frame, text="Cerrar", command=ventana.destroy).pack(pady=10)
    
    def ventana_reporte_morosos(self):
        """Ventana para reporte de morosos"""
        ventana = tk.Toplevel(self.root)
        ventana.title("Reporte de Morosos")
        ventana.geometry("1000x700")
        
        main_frame = ttk.Frame(ventana, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Generar reporte
        reporte = self.reporte_manager.reporte_morosos()
        
        # Estadísticas generales
        stats_frame = ttk.LabelFrame(main_frame, text="Resumen de Morosidad", padding="10")
        stats_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(stats_frame, text=f"Total de Morosos: {reporte['total_morosos']}", 
                 font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky=tk.W)
        ttk.Label(stats_frame, text=f"Deuda Total: S/ {reporte['deuda_total']:.2f}", 
                 font=('Arial', 10, 'bold'), foreground='red').grid(row=0, column=1, padx=20)
        ttk.Label(stats_frame, text=f"Fecha del Reporte: {reporte['fecha_reporte']}", 
                 font=('Arial', 10)).grid(row=0, column=2, padx=20)
        
        # Lista de morosos
        ttk.Label(main_frame, text="Lista Detallada de Morosos:", font=('Arial', 10, 'bold')).pack(anchor=tk.W, pady=(10, 5))
        
        columns = ('Código', 'Estudiante', 'Grado', 'Pensiones Vencidas', 'Deuda Total', 'Tel. Apoderado', 'Primera Fecha Vencida')
        tree = ttk.Treeview(main_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        
        scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        # Cargar datos de morosos
        for moroso in reporte['morosos']:
            tree.insert('', tk.END, values=(
                moroso[0],  # codigo_estudiante
                f"{moroso[1]} {moroso[2]}",  # nombres apellidos
                moroso[3],  # grado
                moroso[6],  # pensiones_vencidas
                f"S/ {moroso[7]:.2f}",  # deuda_total
                moroso[4],  # telefono_apoderado
                moroso[8]   # primera_fecha_vencida
            ))
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Botones de acción
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=10)
        
        def exportar_reporte():
            try:
                from utils import ExportUtils
                export_utils = ExportUtils()
                
                filename = f"reporte_morosos_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
                headers = ['Código', 'Nombres', 'Apellidos', 'Grado', 'Pensiones Vencidas', 'Deuda Total', 'Teléfono', 'Primera Fecha Vencida']
                
                exito, mensaje = export_utils.exportar_a_csv(reporte['morosos'], headers, filename)
                
                if exito:
                    messagebox.showinfo("Éxito", mensaje)
                else:
                    messagebox.showerror("Error", mensaje)
                    
            except Exception as e:
                messagebox.showerror("Error", f"Error al exportar: {str(e)}")
        
        ttk.Button(btn_frame, text="Exportar a CSV", command=exportar_reporte).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Cerrar", command=ventana.destroy).pack(side=tk.RIGHT, padx=5)
    
    def ventana_pensiones_vencidas(self):
        """Ventana para ver pensiones vencidas"""
        ventana = tk.Toplevel(self.root)
        ventana.title("Pensiones Vencidas")
        ventana.geometry("1000x600")
        
        main_frame = ttk.Frame(ventana, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Treeview
        columns = ('Código', 'Estudiante', 'Concepto', 'Mes/Año', 'Monto', 'Vencimiento', 'Días Vencido')
        tree = ttk.Treeview(main_frame, columns=columns, show='headings', height=20)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        
        scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        # Cargar pensiones vencidas
        pensiones_vencidas = self.pension_manager.obtener_pensiones_vencidas()
        
        for pension in pensiones_vencidas:
            dias_vencido = int(pension[14])
            color_tag = 'critico' if dias_vencido > 30 else 'vencido'
            
            tree.insert('', tk.END, values=(
                pension[13],  # codigo_estudiante
                f"{pension[11]} {pension[12]}",  # nombres apellidos
                pension[10],  # concepto
                f"{pension[4]}/{pension[3]}",  # mes/año
                f"S/ {pension[7]:.2f}",  # monto_final
                pension[8],   # fecha_vencimiento
                f"{dias_vencido} días"
            ), tags=(color_tag,))
        
        # Configurar colores
        tree.tag_configure('vencido', background='#ffcccc')
        tree.tag_configure('critico', background='#ff9999')
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        ttk.Button(main_frame, text="Cerrar", command=ventana.destroy).pack(pady=10)
    
    def ventana_aplicar_descuento(self):
        """Ventana para aplicar descuentos"""
        ventana = tk.Toplevel(self.root)
        ventana.title("Aplicar Descuento")
        ventana.geometry("600x400")
        
        main_frame = ttk.Frame(ventana, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Buscar pensión
        ttk.Label(main_frame, text="Buscar Pensión:", font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky=tk.W, pady=5)
        
        ttk.Label(main_frame, text="Código Estudiante:").grid(row=1, column=0, sticky=tk.W, pady=2)
        codigo_entry = ttk.Entry(main_frame, width=20)
        codigo_entry.grid(row=1, column=1, sticky=tk.W, pady=2, padx=(10, 0))
        
        pension_var = tk.StringVar()
        pension_combo = ttk.Combobox(main_frame, textvariable=pension_var, width=50, state="readonly")
        pension_combo.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        
        def buscar_pensiones():
            codigo = codigo_entry.get().strip()
            if codigo:
                estudiantes = self.estudiante_manager.buscar_estudiantes("codigo", codigo)
                if estudiantes:
                    estudiante_id = estudiantes[0][0]
                    pensiones = self.pension_manager.obtener_pensiones_estudiante(estudiante_id)
                    
                    opciones = []
                    for pension in pensiones:
                        if pension[9] == 'pendiente':
                            opciones.append(f"{pension[0]} - {pension[10]} {pension[3]}/{pension[4]} - S/ {pension[7]:.2f}")
                    
                    pension_combo['values'] = opciones
                    if opciones:
                        pension_combo.current(0)
        
        ttk.Button(main_frame, text="Buscar", command=buscar_pensiones).grid(row=1, column=2, padx=10)
        
        # Datos del descuento
        ttk.Label(main_frame, text="Datos del Descuento:", font=('Arial', 10, 'bold')).grid(row=3, column=0, sticky=tk.W, pady=(20, 5))
        
        ttk.Label(main_frame, text="Monto del Descuento:").grid(row=4, column=0, sticky=tk.W, pady=2)
        descuento_entry = ttk.Entry(main_frame, width=20)
        descuento_entry.grid(row=4, column=1, sticky=tk.W, pady=2, padx=(10, 0))
        
        ttk.Label(main_frame, text="Motivo:").grid(row=5, column=0, sticky=tk.W, pady=2)
        motivo_text = tk.Text(main_frame, width=40, height=4)
        motivo_text.grid(row=5, column=1, sticky=tk.W, pady=2, padx=(10, 0))
        
        def aplicar_descuento():
            if not pension_var.get():
                messagebox.showerror("Error", "Seleccione una pensión")
                return
            
            try:
                pension_id = int(pension_var.get().split(' - ')[0])
                descuento = float(descuento_entry.get())
                motivo = motivo_text.get(1.0, tk.END).strip()
                
                exito, mensaje = self.pension_manager.aplicar_descuento(pension_id, descuento, motivo)
                
                if exito:
                    messagebox.showinfo("Éxito", mensaje)
                    ventana.destroy()
                else:
                    messagebox.showerror("Error", mensaje)
                    
            except ValueError:
                messagebox.showerror("Error", "Monto de descuento inválido")
            except Exception as e:
                messagebox.showerror("Error", f"Error al aplicar descuento: {str(e)}")
        
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=6, column=0, columnspan=2, pady=20)
        
        ttk.Button(btn_frame, text="Aplicar Descuento", command=aplicar_descuento).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Cancelar", command=ventana.destroy).pack(side=tk.LEFT, padx=5)
        
        main_frame.columnconfigure(1, weight=1)
    
    def ventana_generar_pensiones_masivas(self):
        """Ventana para generar pensiones masivamente"""
        ventana = tk.Toplevel(self.root)
        ventana.title("Generar Pensiones Masivas")
        ventana.geometry("500x400")
        
        main_frame = ttk.Frame(ventana, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(main_frame, text="Generar Pensiones para Todos los Estudiantes", 
                 font=('Arial', 12, 'bold')).grid(row=0, column=0, columnspan=2, pady=10)
        
        ttk.Label(main_frame, text="Año Académico:").grid(row=1, column=0, sticky=tk.W, pady=5)
        año_entry = ttk.Entry(main_frame, width=10)
        año_entry.insert(0, str(datetime.now().year))
        año_entry.grid(row=1, column=1, sticky=tk.W, pady=5, padx=(10, 0))
        
        ttk.Label(main_frame, text="Mes:").grid(row=2, column=0, sticky=tk.W, pady=5)
        mes_var = tk.StringVar()
        mes_combo = ttk.Combobox(main_frame, textvariable=mes_var, values=[
            "3 - Marzo", "4 - Abril", "5 - Mayo", "6 - Junio", "7 - Julio",
            "8 - Agosto", "9 - Septiembre", "10 - Octubre", "11 - Noviembre", "12 - Diciembre"
        ], state="readonly")
        mes_combo.grid(row=2, column=1, sticky=tk.W, pady=5, padx=(10, 0))
        mes_combo.current(0)
        
        ttk.Label(main_frame, text="Grados (opcional):").grid(row=3, column=0, sticky=tk.W, pady=5)
        grados_frame = ttk.Frame(main_frame)
        grados_frame.grid(row=3, column=1, sticky=tk.W, pady=5, padx=(10, 0))
        
        grados_vars = {}
        grados_list = ["Inicial", "1° Primaria", "2° Primaria", "3° Primaria", "4° Primaria", "5° Primaria", "6° Primaria",
                      "1° Secundaria", "2° Secundaria", "3° Secundaria", "4° Secundaria", "5° Secundaria"]
        
        for i, grado in enumerate(grados_list):
            var = tk.BooleanVar()
            grados_vars[grado] = var
            ttk.Checkbutton(grados_frame, text=grado, variable=var).grid(row=i//3, column=i%3, sticky=tk.W, padx=5)
        
        def generar_pensiones():
            try:
                año = int(año_entry.get())
                mes = int(mes_var.get().split(' - ')[0])
                
                # Obtener grados seleccionados
                grados_seleccionados = [grado for grado, var in grados_vars.items() if var.get()]
                
                exito, mensaje = self.pension_manager.generar_pensiones_masivas(año, mes, grados_seleccionados if grados_seleccionados else None)
                
                if exito:
                    messagebox.showinfo("Éxito", mensaje)
                    ventana.destroy()
                else:
                    messagebox.showerror("Error", mensaje)
                    
            except ValueError:
                messagebox.showerror("Error", "Año inválido")
            except Exception as e:
                messagebox.showerror("Error", f"Error al generar pensiones: {str(e)}")
        
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=20)
        
        ttk.Button(btn_frame, text="Generar Pensiones", command=generar_pensiones).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Cancelar", command=ventana.destroy).pack(side=tk.LEFT, padx=5)
    
    def ventana_reporte_pagos(self):
        """Ventana para reporte de pagos"""
        ventana = tk.Toplevel(self.root)
        ventana.title("Reporte de Pagos")
        ventana.geometry("900x600")
        
        main_frame = ttk.Frame(ventana, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Filtros
        filter_frame = ttk.LabelFrame(main_frame, text="Filtros", padding="10")
        filter_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(filter_frame, text="Fecha Inicio:").grid(row=0, column=0, sticky=tk.W)
        fecha_inicio = ttk.Entry(filter_frame, width=12)
        fecha_inicio.insert(0, date.today().replace(day=1).strftime('%Y-%m-%d'))
        fecha_inicio.grid(row=0, column=1, padx=5)
        
        ttk.Label(filter_frame, text="Fecha Fin:").grid(row=0, column=2, padx=(20, 0), sticky=tk.W)
        fecha_fin = ttk.Entry(filter_frame, width=12)
        fecha_fin.insert(0, date.today().strftime('%Y-%m-%d'))
        fecha_fin.grid(row=0, column=3, padx=5)
        
        def generar_reporte():
            try:
                inicio = fecha_inicio.get()
                fin = fecha_fin.get()
                
                reporte = self.reporte_manager.reporte_pagos_por_periodo(inicio, fin)
                
                # Limpiar resultados anteriores
                for item in tree.get_children():
                    tree.delete(item)
                
                # Mostrar estadísticas
                stats_text.set(f"Período: {reporte['periodo']} | Total Pagos: {reporte['total_pagos']} | "
                              f"Efectivo: S/ {reporte['total_efectivo']:.2f} | "
                              f"Tarjeta: S/ {reporte['total_tarjeta']:.2f} | "
                              f"Transferencia: S/ {reporte['total_transferencia']:.2f} | "
                              f"TOTAL: S/ {reporte['total_general']:.2f}")
                
                # Cargar pagos
                for pago in reporte['pagos']:
                    tree.insert('', tk.END, values=(
                        pago[0][:10],  # fecha
                        pago[4],       # codigo_estudiante
                        f"{pago[5]} {pago[6]}",  # nombres apellidos
                        pago[8],       # concepto
                        f"S/ {pago[1]:.2f}",     # monto
                        pago[2],       # metodo_pago
                        pago[3] or "N/A"        # numero_recibo
                    ))
                
            except Exception as e:
                messagebox.showerror("Error", f"Error al generar reporte: {str(e)}")
        
        ttk.Button(filter_frame, text="Generar Reporte", command=generar_reporte).grid(row=0, column=4, padx=20)
        
        # Estadísticas
        stats_text = tk.StringVar()
        ttk.Label(main_frame, textvariable=stats_text, font=('Arial', 9, 'bold')).pack(anchor=tk.W, pady=5)
        
        # Treeview
        columns = ('Fecha', 'Código', 'Estudiante', 'Concepto', 'Monto', 'Método', 'Recibo')
        tree = ttk.Treeview(main_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)
        
        scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        ttk.Button(main_frame, text="Cerrar", command=ventana.destroy).pack(pady=10)
        
        # Generar reporte inicial
        generar_reporte()
    
    def ventana_ingresos_mensuales(self):
        """Ventana para ingresos mensuales"""
        ventana = tk.Toplevel(self.root)
        ventana.title("Ingresos Mensuales")
        ventana.geometry("800x600")
        
        main_frame = ttk.Frame(ventana, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Selección de año
        filter_frame = ttk.Frame(main_frame)
        filter_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(filter_frame, text="Año:").pack(side=tk.LEFT)
        año_var = tk.StringVar(value=str(datetime.now().year))
        año_combo = ttk.Combobox(filter_frame, textvariable=año_var, 
                                values=[str(y) for y in range(2020, 2030)], width=10)
        año_combo.pack(side=tk.LEFT, padx=5)
        
        def generar_reporte():
            try:
                año = int(año_var.get())
                reporte = self.reporte_manager.reporte_ingresos_mensuales(año)
                
                # Limpiar resultados
                for item in tree.get_children():
                    tree.delete(item)
                
                # Mostrar total del año
                total_text.set(f"Total del Año {año}: S/ {reporte['total_año']:.2f}")
                
                # Cargar datos mensuales
                for mes_data in reporte['ingresos_mensuales']:
                    tree.insert('', tk.END, values=(
                        mes_data['mes'],
                        mes_data['cantidad_pagos'],
                        f"S/ {mes_data['total']:.2f}"
                    ))
                
            except Exception as e:
                messagebox.showerror("Error", f"Error al generar reporte: {str(e)}")
        
        ttk.Button(filter_frame, text="Generar", command=generar_reporte).pack(side=tk.LEFT, padx=10)
        
        # Total del año
        total_text = tk.StringVar()
        ttk.Label(main_frame, textvariable=total_text, font=('Arial', 12, 'bold')).pack(anchor=tk.W, pady=10)
        
        # Treeview
        columns = ('Mes', 'Cantidad Pagos', 'Total Ingresos')
        tree = ttk.Treeview(main_frame, columns=columns, show='headings', height=12)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150)
        
        tree.pack(fill=tk.BOTH, expand=True)
        
        ttk.Button(main_frame, text="Cerrar", command=ventana.destroy).pack(pady=10)
        
        # Generar reporte inicial
        generar_reporte()
    
    def ventana_dashboard_completo(self):
        """Dashboard completo con todas las estadísticas"""
        ventana = tk.Toplevel(self.root)
        ventana.title("Dashboard Completo")
        ventana.geometry("1200x800")
        
        main_frame = ttk.Frame(ventana, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Obtener todos los datos
        dashboard_data = self.reporte_manager.dashboard_resumen()
        reporte_morosos = self.reporte_manager.reporte_morosos()
        reporte_grados = self.reporte_manager.reporte_estudiantes_por_grado()
        
        # Frame superior con estadísticas principales
        stats_frame = ttk.LabelFrame(main_frame, text="Estadísticas Principales", padding="10")
        stats_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Primera fila
        ttk.Label(stats_frame, text=f"👥 Estudiantes Activos: {dashboard_data['estudiantes_activos']}", 
                 font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky=tk.W, padx=10)
        ttk.Label(stats_frame, text=f"📋 Pensiones Pendientes: {dashboard_data['pensiones_pendientes']}", 
                 font=('Arial', 10, 'bold')).grid(row=0, column=1, sticky=tk.W, padx=10)
        ttk.Label(stats_frame, text=f"⚠️ Pensiones Vencidas: {dashboard_data['pensiones_vencidas']}", 
                 font=('Arial', 10, 'bold'), foreground='red').grid(row=0, column=2, sticky=tk.W, padx=10)
        
        # Segunda fila
        ttk.Label(stats_frame, text=f"💰 Ingresos del Mes: S/ {dashboard_data['ingresos_mes_actual']:.2f}", 
                 font=('Arial', 10, 'bold'), foreground='green').grid(row=1, column=0, sticky=tk.W, padx=10, pady=5)
        ttk.Label(stats_frame, text=f"🔴 Total Morosos: {reporte_morosos['total_morosos']}", 
                 font=('Arial', 10, 'bold'), foreground='red').grid(row=1, column=1, sticky=tk.W, padx=10, pady=5)
        ttk.Label(stats_frame, text=f"💸 Deuda Total: S/ {reporte_morosos['deuda_total']:.2f}", 
                 font=('Arial', 10, 'bold'), foreground='red').grid(row=1, column=2, sticky=tk.W, padx=10, pady=5)
        
        # Frame con gráficos/tablas
        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Estudiantes por grado
        grado_frame = ttk.LabelFrame(content_frame, text="Estudiantes por Grado", padding="10")
        grado_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        grado_tree = ttk.Treeview(grado_frame, columns=('Grado', 'Total', 'Activos'), show='headings', height=10)
        grado_tree.heading('Grado', text='Grado')
        grado_tree.heading('Total', text='Total')
        grado_tree.heading('Activos', text='Activos')
        
        for grado in reporte_grados['por_grado']:
            grado_tree.insert('', tk.END, values=(grado[0], grado[1], grado[2]))
        
        grado_tree.pack(fill=tk.BOTH, expand=True)
        
        # Top morosos
        moroso_frame = ttk.LabelFrame(content_frame, text="Top 10 Morosos", padding="10")
        moroso_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        moroso_tree = ttk.Treeview(moroso_frame, columns=('Estudiante', 'Deuda'), show='headings', height=10)
        moroso_tree.heading('Estudiante', text='Estudiante')
        moroso_tree.heading('Deuda', text='Deuda')
        
        for moroso in reporte_morosos['morosos'][:10]:  # Top 10
            moroso_tree.insert('', tk.END, values=(
                f"{moroso[1]} {moroso[2]}",
                f"S/ {moroso[7]:.2f}"
            ))
        
        moroso_tree.pack(fill=tk.BOTH, expand=True)
        
        ttk.Button(main_frame, text="Cerrar", command=ventana.destroy).pack(pady=10)
    
    def ejecutar_revision_manual(self):
        """Ejecuta revisión manual del sistema"""
        try:
            exito, mensaje = self.alerta_manager.ejecutar_revision_automatica()
            if exito:
                messagebox.showinfo("Revisión Completada", mensaje)
                # Actualizar dashboard
                for child in self.root.winfo_children()[0].winfo_children():
                    if isinstance(child, ttk.LabelFrame) and "Dashboard" in str(child.cget('text')):
                        self.actualizar_dashboard(child)
                        break
            else:
                messagebox.showerror("Error", mensaje)
        except Exception as e:
            messagebox.showerror("Error", f"Error en revisión: {str(e)}")
    
    def crear_backup(self):
        """Crea backup de la base de datos"""
        try:
            from utils import BackupManager
            backup_manager = BackupManager()
            exito, mensaje = backup_manager.crear_backup()
            
            if exito:
                messagebox.showinfo("Backup Creado", mensaje)
            else:
                messagebox.showerror("Error", mensaje)
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al crear backup: {str(e)}")
    
    def ventana_configuracion(self):
        """Ventana de configuración del sistema"""
        ventana = tk.Toplevel(self.root)
        ventana.title("Configuración del Sistema")
        ventana.geometry("600x500")
        
        main_frame = ttk.Frame(ventana, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(main_frame, text="Configuración del Sistema", 
                 font=('Arial', 14, 'bold')).pack(pady=(0, 20))
        
        # Obtener configuración actual
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT clave, valor, descripcion FROM configuracion')
        configs = cursor.fetchall()
        conn.close()
        
        entries = {}
        
        for i, (clave, valor, descripcion) in enumerate(configs):
            ttk.Label(main_frame, text=f"{descripcion}:", font=('Arial', 9, 'bold')).pack(anchor=tk.W, pady=(10, 2))
            entry = ttk.Entry(main_frame, width=50)
            entry.insert(0, valor)
            entry.pack(anchor=tk.W, pady=(0, 5))
            entries[clave] = entry
        
        def guardar_configuracion():
            try:
                conn = self.db.get_connection()
                cursor = conn.cursor()
                
                for clave, entry in entries.items():
                    nuevo_valor = entry.get().strip()
                    cursor.execute('''
                        UPDATE configuracion 
                        SET valor = ?, fecha_modificacion = CURRENT_TIMESTAMP
                        WHERE clave = ?
                    ''', (nuevo_valor, clave))
                
                conn.commit()
                conn.close()
                
                messagebox.showinfo("Éxito", "Configuración guardada correctamente")
                ventana.destroy()
                
            except Exception as e:
                messagebox.showerror("Error", f"Error al guardar configuración: {str(e)}")
        
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(pady=20)
        
        ttk.Button(btn_frame, text="Guardar", command=guardar_configuracion).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Cancelar", command=ventana.destroy).pack(side=tk.LEFT, padx=5)

def main():
    root = tk.Tk()
    app = SistemaPensionColegio(root)
    root.mainloop()

if __name__ == "__main__":
    main()