import psycopg2
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

# ===================== CONFIGURACION BASE DE DATOS =====================
DB_CONFIG = {
    'host': 'localhost',
    'port': '5432',
    'dbname': 'proyectof',  # Nombre de la base de datos
    'user': 'postgres', # Usuario de la base de datos
    'password': '1234' # Contraseña del usuario
}

# ==========================================
def conectar_db():
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        return conn
    except Exception as e:
        messagebox.showerror("Error BD", f"No se pudo conectar a la base de datos.\n{e}")
        return None

# ===================== ALGORITMOS (Estructuras Discretas) =====================

# Insertion Sort por clave

def insertion_sort(lista, clave_fn):
    arr = lista[:]  
    for i in range(1, len(arr)):
        actual = arr[i]
        j = i - 1
        while j >= 0 and clave_fn(arr[j]) > clave_fn(actual):
            arr[j + 1] = arr[j]
            j -= 1
        arr[j + 1] = actual
    return arr

# Selection Sort por clave

def selection_sort(lista, clave_fn):
    arr = lista[:]  # copia
    n = len(arr)
    for i in range(n):
        min_idx = i
        for j in range(i + 1, n):
            if clave_fn(arr[j]) < clave_fn(arr[min_idx]):
                min_idx = j
        arr[i], arr[min_idx] = arr[min_idx], arr[i]
    return arr

# Búsqueda binaria (lista debe estar ordenada por la misma clave de búsqueda)

def busqueda_binaria(lista, objetivo, clave_fn):
    ini, fin = 0, len(lista) - 1
    while ini <= fin:
        mid = (ini + fin) // 2
        val = clave_fn(lista[mid])
        if val == objetivo:
            return mid
        if val < objetivo:
            ini = mid + 1
        else:
            fin = mid - 1
    return -1

# ===================== APP =====================
class App:
    def __init__(self):
        self.usuario_logueado = None
        self.rol = None
        self.root_login = tk.Tk()
        self.root_login.title("Login - Pizzería")
        self.root_login.geometry("360x200")
        self._build_login()
        self.root_login.mainloop()

    # ---------------- LOGIN UI ----------------
    def _build_login(self):
        frame = ttk.Frame(self.root_login, padding=20)
        frame.pack(expand=True, fill="both")

        ttk.Label(frame, text="Usuario:").grid(row=0, column=0, sticky="w")
        self.var_user = tk.StringVar()
        ttk.Entry(frame, textvariable=self.var_user).grid(row=0, column=1, sticky="ew")

        ttk.Label(frame, text="Contraseña:").grid(row=1, column=0, sticky="w")
        self.var_pass = tk.StringVar()
        ttk.Entry(frame, textvariable=self.var_pass, show="*").grid(row=1, column=1, sticky="ew")

        frame.columnconfigure(1, weight=1)

        ttk.Button(frame, text="Ingresar", command=self.verificar_login).grid(row=2, column=0, columnspan=2, pady=10)

    def verificar_login(self):
        u, p = self.var_user.get().strip(), self.var_pass.get().strip()
        if not u or not p:
            messagebox.showwarning("Login", "Ingrese usuario y contraseña")
            return
        conn = conectar_db()
        if not conn:
            return
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT rol FROM usuario WHERE nombre_usuario=%s AND contrasena=%s", (u, p))
                row = cur.fetchone()
            conn.close()
        except Exception as e:
            conn.close()
            messagebox.showerror("Error", f"Fallo consulta de login: {e}")
            return
        if row:
            self.usuario_logueado = u
            self.rol = row[0]
            messagebox.showinfo("Bienvenido", f"Hola {u} (rol: {self.rol})")
            self.root_login.destroy()
            self._build_main()
        else:
            messagebox.showerror("Login", "Usuario o contraseña incorrectos")

    # ---------------- MAIN UI ----------------
    def _build_main(self):
        self.root = tk.Tk()
        self.root.title("Sistema de Inventario - Pizzería")
        self.root.geometry("920x560")

        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        m_gestion = tk.Menu(menubar, tearoff=0)
        m_gestion.add_command(label="Clientes", command=self.ventana_clientes)
        if self.rol == "administrador":
            m_gestion.add_command(label="Usuarios", command=self.ventana_usuarios)
        menubar.add_cascade(label="Gestión", menu=m_gestion)

        m_sesion = tk.Menu(menubar, tearoff=0)
        m_sesion.add_command(label="Salir", command=self.root.destroy)
        menubar.add_cascade(label="Sesión", menu=m_sesion)

        ttk.Label(self.root, text=f"Usuario: {self.usuario_logueado} | Rol: {self.rol}", padding=10).pack(anchor="w")
        ttk.Label(self.root, text="Menú principal", font=("Segoe UI", 14, "bold"), padding=10).pack(anchor="w")

        if self.rol == "vendedor":
            ttk.Button(self.root, text="Gestión de Clientes", command=self.ventana_clientes).pack(pady=10)
            ttk.Button(self.root, text="Gestión de Productos", command=self.ventana_productos).pack(pady=10)
            ttk.Button(self.root, text="Registro de Pedidos", command=self.ventana_pedidos).pack(pady=10)
            ttk.Button(self.root, text="Salir", command=self.root.destroy).pack(pady=10)

        if self.rol == "administrador":
            ttk.Button(self.root, text="Gestión de Usuarios", command=self.ventana_usuarios).pack(pady=10)
            ttk.Button(self.root, text="Reporte Ventas por Forma de Pago", command=self.reporte_forma_pago).pack(pady=10)
            ttk.Button(self.root, text="Reporte Ventas por Cliente", command=self.reporte_por_cliente).pack(pady=10)
            ttk.Button(self.root, text="Reporte Ventas por Producto", command=self.reporte_por_producto).pack(pady=10)
            ttk.Button(self.root, text="Salir", command=self.root.destroy).pack(pady=10)

        self.root.mainloop()
    
    # ---------------- CRUD CLIENTES WINDOW ----------------
    def ventana_clientes(self):
        win = tk.Toplevel(self.root)
        win.title("Gestión de Clientes")
        win.geometry("900x520")

        # --- Controles superiores: búsqueda y ordenamiento ---
        top = ttk.Frame(win, padding=8)
        top.pack(fill="x")

        ttk.Label(top, text="Buscar por nombre:").grid(row=0, column=0, sticky="w")
        self.var_buscar = tk.StringVar()
        ent_buscar = ttk.Entry(top, textvariable=self.var_buscar, width=30)
        ent_buscar.grid(row=0, column=1, padx=6)

        ttk.Button(top, text="Búsqueda Binaria", command=self.buscar_cliente).grid(row=0, column=2)

        ttk.Separator(top, orient="vertical").grid(row=0, column=3, padx=10, sticky="ns")

        ttk.Label(top, text="Ordenar por:").grid(row=0, column=4, sticky="e")
        ttk.Button(top, text="Nombre (Insertion)", command=lambda: self.ordenar_clientes('insertion', 'nombre')).grid(row=0, column=5, padx=4)
        ##ttk.Button(top, text="Correo (Selection)", command=lambda: self.ordenar_clientes('selection', 'correo')).grid(row=0, column=6, padx=4)

        # --- Tabla ---
        cols = ("ID", "Nombre", "Dirección", "Teléfono", "Correo")
        self.tree = ttk.Treeview(win, columns=cols, show="headings", height=12)
        for c in cols:
            self.tree.heading(c, text=c)
        self.tree.column("ID", width=60, anchor="e")
        self.tree.column("Nombre", width=180)
        self.tree.column("Dirección", width=200)
        self.tree.column("Teléfono", width=110)
        self.tree.column("Correo", width=220)
        self.tree.pack(fill="both", expand=True, padx=8, pady=6)

        self.tree.bind("<<TreeviewSelect>>", self.on_select_cliente)

        # --- Formulario CRUD ---
        form = ttk.LabelFrame(win, text="Formulario", padding=10)
        form.pack(fill="x", padx=8, pady=4)

        self.var_id = tk.StringVar()
        self.var_nombre = tk.StringVar()
        self.var_dir = tk.StringVar()
        self.var_tel = tk.StringVar()
        self.var_mail = tk.StringVar()

        ttk.Label(form, text="ID:").grid(row=0, column=0, sticky="w")
        ttk.Entry(form, textvariable=self.var_id, state="readonly", width=8).grid(row=0, column=1, sticky="w")

        ttk.Label(form, text="Nombre:").grid(row=0, column=2, sticky="w")
        ttk.Entry(form, textvariable=self.var_nombre, width=26).grid(row=0, column=3, sticky="w")

        ttk.Label(form, text="Dirección:").grid(row=1, column=0, sticky="w")
        ttk.Entry(form, textvariable=self.var_dir, width=40).grid(row=1, column=1, columnspan=3, sticky="we")

        ttk.Label(form, text="Teléfono:").grid(row=2, column=0, sticky="w")
        ttk.Entry(form, textvariable=self.var_tel, width=18).grid(row=2, column=1, sticky="w")

        ttk.Label(form, text="Correo:").grid(row=2, column=2, sticky="w")
        ttk.Entry(form, textvariable=self.var_mail, width=26).grid(row=2, column=3, sticky="w")

        # --- Botones CRUD ---
        btns = ttk.Frame(win, padding=8)
        btns.pack(fill="x")
        ttk.Button(btns, text="Nuevo", command=self.limpiar_form).pack(side="left")
        ttk.Button(btns, text="Agregar", command=self.agregar_cliente).pack(side="left", padx=6)
        ttk.Button(btns, text="Actualizar", command=self.actualizar_cliente).pack(side="left", padx=6)
        ttk.Button(btns, text="Eliminar", command=self.eliminar_cliente).pack(side="left", padx=6)
        ttk.Button(btns, text="Recargar", command=self.cargar_clientes).pack(side="left", padx=6)

        self.cargar_clientes()

    # ---------------- Eventos/acciones Clientes ----------------
    def cargar_clientes(self):
        # Lee de BD y llena la tabla
        conn = conectar_db()
        if not conn:
            return
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT id_cliente, nombre_cliente, direccion, telefono, correo FROM cliente ORDER BY id_cliente")
                rows = cur.fetchall()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar clientes: {e}")
            conn.close()
            return
        conn.close()

        # Guarda copia local para ordenar/buscar
        self._clientes_cache = [
            {
                'id': r[0],
                'nombre': r[1],
                'direccion': r[2],
                'telefono': r[3],
                'correo': r[4]
            } for r in rows
        ]
        # Mostrar en tabla
        for item in self.tree.get_children():
            self.tree.delete(item)
        for r in self._clientes_cache:
            self.tree.insert('', 'end', values=(r['id'], r['nombre'], r['direccion'], r['telefono'], r['correo']))

    def limpiar_form(self):
        self.var_id.set("")
        self.var_nombre.set("")
        self.var_dir.set("")
        self.var_tel.set("")
        self.var_mail.set("")

    def on_select_cliente(self, event):
        sel = self.tree.selection()
        if not sel:
            return
        vals = self.tree.item(sel[0], 'values')
        self.var_id.set(vals[0])
        self.var_nombre.set(vals[1])
        self.var_dir.set(vals[2])
        self.var_tel.set(vals[3])
        self.var_mail.set(vals[4])

    def validar_cliente(self, nombre, direccion, telefono, correo, validar_unicos=True, id_actual=None):
        if not nombre or not direccion or not telefono or not correo:
            messagebox.showwarning("Validación", "Todos los campos son obligatorios")
            return False
        if '@' not in correo or '.' not in correo.split('@')[-1]:
            messagebox.showwarning("Validación", "Correo no válido")
            return False
        if validar_unicos:
            # validar nombre único por la restricción de la tabla
            conn = conectar_db()
            if not conn:
                return False
            try:
                with conn.cursor() as cur:
                    cur.execute("SELECT id_cliente FROM cliente WHERE nombre_cliente=%s", (nombre,))
                    row = cur.fetchone()
            finally:
                conn.close()
            if row and (id_actual is None or row[0] != id_actual):
                messagebox.showwarning("Validación", "El nombre de cliente ya existe")
                return False
        return True

    def agregar_cliente(self):
        nombre = self.var_nombre.get().strip()
        direccion = self.var_dir.get().strip()
        telefono = self.var_tel.get().strip()
        correo = self.var_mail.get().strip()

        if not self.validar_cliente(nombre, direccion, telefono, correo, validar_unicos=True):
            return
        conn = conectar_db()
        if not conn:
            return
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO cliente (nombre_cliente, direccion, telefono, correo)
                    VALUES (%s, %s, %s, %s)
                """, (nombre, direccion, telefono, correo))
                conn.commit()
            messagebox.showinfo("Éxito", "Cliente agregado")
            self.cargar_clientes()
            self.limpiar_form()
        except Exception as e:
            conn.rollback()
            messagebox.showerror("Error", f"No se pudo agregar: {e}")
        finally:
            conn.close()

    def actualizar_cliente(self):
        if not self.var_id.get():
            messagebox.showwarning("Actualizar", "Seleccione un cliente")
            return
        idc = int(self.var_id.get())
        nombre = self.var_nombre.get().strip()
        direccion = self.var_dir.get().strip()
        telefono = self.var_tel.get().strip()
        correo = self.var_mail.get().strip()

        if not self.validar_cliente(nombre, direccion, telefono, correo, validar_unicos=True, id_actual=idc):
            return
        conn = conectar_db()
        if not conn:
            return
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    UPDATE cliente
                       SET nombre_cliente=%s, direccion=%s, telefono=%s, correo=%s
                     WHERE id_cliente=%s
                """, (nombre, direccion, telefono, correo, idc))
                conn.commit()
            messagebox.showinfo("Éxito", "Cliente actualizado")
            self.cargar_clientes()
        except Exception as e:
            conn.rollback()
            messagebox.showerror("Error", f"No se pudo actualizar: {e}")
        finally:
            conn.close()

    def eliminar_cliente(self):
        if not self.var_id.get():
            messagebox.showwarning("Eliminar", "Seleccione un cliente")
            return
        idc = int(self.var_id.get())
        if not messagebox.askyesno("Confirmar", f"¿Eliminar cliente ID {idc}?"):
            return
        conn = conectar_db()
        if not conn:
            return
        try:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM cliente WHERE id_cliente=%s", (idc,))
                conn.commit()
            messagebox.showinfo("Éxito", "Cliente eliminado")
            self.cargar_clientes()
            self.limpiar_form()
        except Exception as e:
            conn.rollback()
            messagebox.showerror("Error", f"No se pudo eliminar: {e}")
        finally:
            conn.close()

    def ordenar_clientes(self, metodo, campo):
        if not hasattr(self, '_clientes_cache'):
            return
        clave_map = {
            'nombre': lambda c: (c['nombre'] or '').lower(),
            'correo': lambda c: (c['correo'] or '').lower(),
        }
        clave_fn = clave_map.get(campo, lambda c: c['id'])
        data = self._clientes_cache
        if metodo == 'insertion':
            ordenados = insertion_sort(data, clave_fn)
        else:
            ordenados = selection_sort(data, clave_fn)
        # refrescar tabla
        for item in self.tree.get_children():
            self.tree.delete(item)
        for r in ordenados:
            self.tree.insert('', 'end', values=(r['id'], r['nombre'], r['direccion'], r['telefono'], r['correo']))
        # guardar la lista ordenada para que la búsqueda binaria tenga sentido
        self._clientes_cache = ordenados

    def buscar_cliente(self):
        objetivo = self.var_buscar.get().strip().lower()
        if not objetivo:
            messagebox.showinfo("Buscar", "Ingrese un nombre a buscar")
            return
        if not hasattr(self, '_clientes_cache') or not self._clientes_cache:
            return
        # asegurar que esté ordenado por nombre antes de buscar
        self._clientes_cache = insertion_sort(self._clientes_cache, lambda c: (c['nombre'] or '').lower())
        idx = busqueda_binaria(self._clientes_cache, objetivo, lambda c: (c['nombre'] or '').lower())
        if idx == -1:
            messagebox.showinfo("Buscar", f"No se encontró '{objetivo}'")
            return
        # seleccionar en la tabla
        encontrado = self._clientes_cache[idx]
        # buscar el item con ese ID
        for iid in self.tree.get_children():
            vals = self.tree.item(iid, 'values')
            if int(vals[0]) == encontrado['id']:
                self.tree.selection_set(iid)
                self.tree.see(iid)
                self.on_select_cliente(None)
                break
            
 # ---------------- CRUD PRODUCTOS ----------------
    def ventana_productos(self):
        win = tk.Toplevel(self.root)
        win.title("Gestión de Productos")
        win.geometry("600x400")
        
        cols = ("ID", "Nombre", "Precio")
        tabla = ttk.Treeview(win, columns=cols, show="headings")
        for col in cols:
            tabla.heading(col, text=col)
        tabla.pack(fill="both", expand=True)
        
        def cargar_productos():
            for fila in tabla.get_children():
                tabla.delete(fila)
            conn = conectar_db()
            cur = conn.cursor()
            cur.execute("SELECT * FROM producto")
            for row in cur.fetchall():
                tabla.insert("", tk.END, values=row)
            conn.close()

        def agregar_producto():
            nombre = entry_nombre.get()
            precio = entry_precio.get()
            conn = conectar_db()
            cur = conn.cursor()
            cur.execute("INSERT INTO producto (nombre_producto, precio) VALUES (%s, %s)", (nombre, precio))
            conn.commit()
            conn.close()
            cargar_productos()
        
        frame_form = tk.Frame(win)
        frame_form.pack(pady=10)
        tk.Label(frame_form, text="Nombre").grid(row=0, column=0)
        entry_nombre = tk.Entry(frame_form); entry_nombre.grid(row=0, column=1)
        tk.Label(frame_form, text="Precio").grid(row=1, column=0)
        entry_precio = tk.Entry(frame_form); entry_precio.grid(row=1, column=1)
        ttk.Button(frame_form, text="Agregar", command=agregar_producto).grid(row=2, column=0, columnspan=2, pady=5)
        
        cargar_productos()
  # ----------------CRUD PEDIDOS ----------------
    def ventana_pedidos(self):
        win = tk.Toplevel(self.root)
        win.title("Registro de Pedidos")
        win.geometry("800x800")

        tk.Label(win, text="Cliente:").grid(row=0, column=0)
        cb_cliente = ttk.Combobox(win)
        cb_cliente.grid(row=0, column=1)

        tk.Label(win, text="Forma de pago:").grid(row=0, column=2)
        cb_pago = ttk.Combobox(win)
        cb_pago.grid(row=0, column=3)

        tk.Label(win, text="Producto:").grid(row=1, column=0)
        cb_producto = ttk.Combobox(win)
        cb_producto.grid(row=1, column=1)

        tk.Label(win, text="Cantidad:").grid(row=1, column=2)
        entry_cantidad = tk.Entry(win)
        entry_cantidad.grid(row=1, column=3)

        cols = ("Producto", "Cantidad", "Precio Unitario", "Subtotal")
        tabla_detalle = ttk.Treeview(win, columns=cols, show="headings")
        for col in cols:
            tabla_detalle.heading(col, text=col)
        tabla_detalle.grid(row=2, column=0, columnspan=4, pady=10)

        lbl_total = tk.Label(win, text="Total: $0.00", font=("Arial", 14))
        lbl_total.grid(row=3, column=0, columnspan=4)

        carrito = []

        def cargar_comboboxes():
            conn = conectar_db()
            cur = conn.cursor()
            cur.execute("SELECT id_cliente, nombre_cliente FROM cliente")
            cb_cliente["values"] = [f"{r[0]} - {r[1]}" for r in cur.fetchall()]
            cur.execute("SELECT id_forma_pago, forma_pago FROM forma_pago")
            cb_pago["values"] = [f"{r[0]} - {r[1]}" for r in cur.fetchall()]
            cur.execute("SELECT id_producto, nombre_producto, precio FROM producto")
            cb_producto["values"] = [f"{r[0]} - {r[1]} - ${r[2]}" for r in cur.fetchall()]
            conn.close()

        def agregar_a_carrito():
            if not cb_producto.get() or not entry_cantidad.get():
                return
            id_prod = int(cb_producto.get().split(" - ")[0])
            nombre_prod = cb_producto.get().split(" - ")[1]
            precio_unit = float(cb_producto.get().split(" - $")[1])
            cantidad = int(entry_cantidad.get())
            subtotal = precio_unit * cantidad
            carrito.append((id_prod, nombre_prod, cantidad, precio_unit, subtotal))
            tabla_detalle.insert("", tk.END, values=(nombre_prod, cantidad, precio_unit, subtotal))
            actualizar_total()

        def actualizar_total():
            total = sum(item[4] for item in carrito)
            lbl_total.config(text=f"Total: ${total:.2f}")

        def registrar_pedido():
            if not carrito or not cb_cliente.get() or not cb_pago.get():
                messagebox.showwarning("Advertencia", "Complete todos los datos del pedido")
                return
            id_cliente = int(cb_cliente.get().split(" - ")[0])
            id_pago = int(cb_pago.get().split(" - ")[0])
            total = sum(item[4] for item in carrito)
            conn = conectar_db()
            cur = conn.cursor()
            cur.execute("INSERT INTO pedido (id_cliente, fecha, id_forma_pago, total) VALUES (%s, CURRENT_DATE, %s, %s) RETURNING id_pedido", (id_cliente, id_pago, total))
            id_pedido = cur.fetchone()[0]
            for item in carrito:
                cur.execute("INSERT INTO detalle_pedido (id_pedido, id_producto, cantidad, subtotal) VALUES (%s, %s, %s, %s)", (id_pedido, item[0], item[2], item[4]))
            conn.commit()
            conn.close()
            messagebox.showinfo("Éxito", "Pedido registrado correctamente")
            win.destroy()

        ttk.Button(win, text="Agregar al carrito", command=agregar_a_carrito).grid(row=5, column=0, columnspan=4, padx=5)
        ttk.Button(win, text="Registrar Pedido", command=registrar_pedido).grid(row=4, column=0, columnspan=4, pady=10)

        cargar_comboboxes()
        
    def reporte_forma_pago(self):
        win = tk.Toplevel(self.root)
        win.title("Reporte de Ventas por Forma de Pago")
        win.geometry("500x400")

        cols = ("Forma de Pago", "Cantidad Ventas", "Total Vendido")
        tabla = ttk.Treeview(win, columns=cols, show="headings")
        for col in cols:
            tabla.heading(col, text=col)
        tabla.pack(fill="both", expand=True, padx=10, pady=10)

        conn = conectar_db()
        cur = conn.cursor()
        cur.execute("""
            SELECT f.forma_pago, COUNT(p.id_pedido) AS cantidad_ventas, SUM(p.total) AS total_vendido
            FROM pedido p
            JOIN forma_pago f ON p.id_forma_pago = f.id_forma_pago
            GROUP BY f.forma_pago
            ORDER BY cantidad_ventas DESC
        """)
        for row in cur.fetchall():
            tabla.insert("", tk.END, values=row)
        conn.close()

    def reporte_por_cliente(self):
        win = tk.Toplevel(self.root)
        win.title("Reporte de Ventas por Cliente")
        win.geometry("500x400")

        cols = ("Cliente", "Cantidad Pedidos", "Total Gastado")
        tabla = ttk.Treeview(win, columns=cols, show="headings")
        for col in cols:
            tabla.heading(col, text=col)
        tabla.pack(fill="both", expand=True, padx=10, pady=10)

        conn = conectar_db()
        cur = conn.cursor()
        cur.execute("""
            SELECT c.nombre_cliente, COUNT(p.id_pedido), SUM(p.total)
            FROM pedido p
            JOIN cliente c ON p.id_cliente = c.id_cliente
            GROUP BY c.nombre_cliente
            ORDER BY SUM(p.total) DESC
        """)
        for row in cur.fetchall():
            tabla.insert("", tk.END, values=row)
        conn.close()

    def reporte_por_producto(self):
        win = tk.Toplevel(self.root)
        win.title("Reporte de Ventas por Producto")
        win.geometry("500x400")

        cols = ("Producto", "Cantidad Vendida", "Total Vendido")
        tabla = ttk.Treeview(win, columns=cols, show="headings")
        for col in cols:
            tabla.heading(col, text=col)
        tabla.pack(fill="both", expand=True, padx=10, pady=10)

        conn = conectar_db()
        cur = conn.cursor()
        cur.execute("""
            SELECT pr.nombre_producto, SUM(dp.cantidad), SUM(dp.subtotal)
            FROM detalle_pedido dp
            JOIN producto pr ON dp.id_producto = pr.id_producto
            GROUP BY pr.nombre_producto
            ORDER BY SUM(dp.cantidad) DESC
        """)
        for row in cur.fetchall():
            tabla.insert("", tk.END, values=row)
        conn.close()

        # ---------------- USUARIOS (solo admin) ----------------
    def ventana_usuarios(self):
        win = tk.Toplevel(self.root)
        win.title("Gestión de Usuarios")
        win.geometry("600x400")

        cols = ("ID", "Usuario", "Rol")
        tabla = ttk.Treeview(win, columns=cols, show="headings")
        for col in cols:
            tabla.heading(col, text=col)
        tabla.pack(fill="both", expand=True, padx=10, pady=10)

        def cargar_usuarios():
            for fila in tabla.get_children():
                tabla.delete(fila)
            conn = conectar_db()
            cur = conn.cursor()
            cur.execute("SELECT id_usuario, nombre_usuario, rol FROM usuario")
            for row in cur.fetchall():
                tabla.insert("", tk.END, values=row)
            conn.close()

        def agregar_usuario():
            nombre = entry_nombre.get().strip()
            password = entry_pass.get().strip()
            rol = cb_rol.get().strip()
            if not nombre or not password or not rol:
                messagebox.showwarning("Advertencia", "Complete todos los campos")
                return
            conn = conectar_db()
            cur = conn.cursor()
            cur.execute("INSERT INTO usuario (nombre_usuario, contrasena, rol) VALUES (%s, %s, %s)",
                        (nombre, password, rol))
            conn.commit()
            conn.close()
            cargar_usuarios()

        def eliminar_usuario():
            sel = tabla.selection()
            if not sel:
                return
            idu = tabla.item(sel[0], 'values')[0]
            if not messagebox.askyesno("Confirmar", f"¿Eliminar usuario ID {idu}?"):
                return
            conn = conectar_db()
            cur = conn.cursor()
            cur.execute("DELETE FROM usuario WHERE id_usuario=%s", (idu,))
            conn.commit()
            conn.close()
            cargar_usuarios()

        frame_form = ttk.Frame(win, padding=10)
        frame_form.pack(fill="x")
        ttk.Label(frame_form, text="Usuario:").grid(row=0, column=0)
        entry_nombre = ttk.Entry(frame_form); entry_nombre.grid(row=0, column=1)
        ttk.Label(frame_form, text="Contraseña:").grid(row=1, column=0)
        entry_pass = ttk.Entry(frame_form, show="*"); entry_pass.grid(row=1, column=1)
        ttk.Label(frame_form, text="Rol:").grid(row=2, column=0)
        cb_rol = ttk.Combobox(frame_form, values=["vendedor", "administrador"]); cb_rol.grid(row=2, column=1)

        ttk.Button(frame_form, text="Agregar Usuario", command=agregar_usuario).grid(row=3, column=0, columnspan=2, pady=5)
        ttk.Button(frame_form, text="Eliminar Usuario", command=eliminar_usuario).grid(row=4, column=0, columnspan=2, pady=5)

        cargar_usuarios()

if __name__ == '__main__':
    App()
