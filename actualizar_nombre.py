from database import DatabaseManager

# Actualizar nombre del colegio
db = DatabaseManager()
conn = db.get_connection()
cursor = conn.cursor()

cursor.execute('UPDATE configuracion SET valor = ? WHERE clave = ?', 
               ("Colegio Habich", "nombre_colegio"))

conn.commit()
conn.close()

print("✓ Nombre del colegio actualizado a: Colegio Habich")