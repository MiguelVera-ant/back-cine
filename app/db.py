import logging
import oracledb
import os
from dotenv import load_dotenv
import datetime 

load_dotenv()

# Configura logging
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')
LOGGER = logging.getLogger("CINEMA_BD")

def get_connection():
    try:
        oracledb.init_oracle_client(
            lib_dir=os.getenv("INSTANT_CLIENT"), # HAY QUE DARCARGAR EL INSTANT CLIENT EN DISCO LOCAL C
            config_dir=os.getenv("CONFIG_WALLET") # LA CARPETA DE WALLET
        )
    
        conn =  oracledb.connect(
            user=os.getenv("ORACLE_USER"),
            password=os.getenv("ORACLE_PASSWORD"),
            dsn=os.getenv("ORACLE_DSN"),
            wallet_location=os.getenv("ORACLE_WALLET_DIR"),
            # wallet_password=os.getenv("ORACLE_PASSWORD"),
            # mode=oracledb.DEFAULT_AUTH
        )
        LOGGER.info("Conexión a BD Oracle exitosa.")
        return conn
    except oracledb.DatabaseError as e:
        error, = e.args
        LOGGER.error(f"Error de conexión Oracle: {error.message}")
        raise
    except Exception as e:
        LOGGER.error(f"Error inesperado: {str(e)}")
        raise

# ------------------------
# PELICULAS
# ------------------------

def get_all_peliculas():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT p.ID_PELICULA, p.TITULO, p.CLASIFICACION, DURACION_MINUTOS
        FROM PELICULA P
    """)
    rows = cursor.fetchall()
    peliculas = []

    for row in rows:
        pelicula = {
            "id_pelicula": row[0],                      
            "titulo": row[1],
            "clasificacion": row[2],
            "duracion_minutos": row[3]                
        }
        peliculas.append(pelicula)

    cursor.close()
    conn.close()
    return peliculas

def insert_pelicula(titulo:str, clasificacion, duracion, formato, fecha_estreno):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO PELICULA (TITULO, CLASIFICACION, DURACION_MINUTOS, FORMATO, FECHA_ESTRENO)
        VALUES (:1, :2, :3, :4, TO_DATE(:5, 'YYYY-MM-DD'))
    """, (titulo,clasificacion, duracion, formato, fecha_estreno))
    conn.commit()
    cursor.close()
    conn.close()

# ------------------------
# CLIENTES
# ------------------------

def get_all_clientes():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""SELECT c.id_persona, p.nombre, p.apellido, p.documento, p.email, p.telefono, tc.nombre as tipo_cliente
    FROM CLIENTE c INNER JOIN PERSONA p ON c.id_persona = p.id_persona INNER JOIN TIPO_CLIENTE tc ON c.id_tipo_cliente = tc.id_tipo_cliente
    """)
    rows = cursor.fetchall()
    columns = [col[0].lower() for col in cursor.description]
    cursor.close()
    conn.close()
    # Devuelve lista de clientes como diccionarios
    return [dict(zip(columns, row)) for row in rows]

def get_all_empleados():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""SELECT e.id_persona, p.nombre, p.apellido, p.documento, p.email, p.telefono, c.nombre as cargo, e.fecha_contratacion, e.departamento, e.salario, e.horario
    FROM EMPLEADO e INNER JOIN PERSONA p ON e.id_persona = p.id_persona INNER JOIN CARGO c ON e.id_cargo = c.id_cargo
    """)
    rows = cursor.fetchall()
    columns = [col[0].lower() for col in cursor.description]
    cursor.close()
    conn.close()
    # Devuelve lista de empleados como diccionarios
    return [dict(zip(columns, row)) for row in rows]

def get_cargos():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""SELECT * FROM CARGO""")
    rows = cursor.fetchall()
    columns = [col[0].lower() for col in cursor.description]
    cursor.close()
    conn.close()
    # Devuelve lista de cargos como diccionarios
    return [dict(zip(columns, row)) for row in rows]

def get_tipo_clientes():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""SELECT * FROM TIPO_CLIENTE""")
    rows = cursor.fetchall()
    columns = [col[0].lower() for col in cursor.description]
    cursor.close()
    conn.close()
    # Devuelve lista de clientes como diccionarios
    return [dict(zip(columns, row)) for row in rows]

# ------------------------
# VENTAS
# ------------------------

def registrar_venta(venta):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO VENTA (ID_PERSONA, TOTAL, METODO_PAGO, FECHA) VALUES (:1, :2, :3, SYSDATE)",
        (venta.id_persona, venta.total, venta.metodo_pago)
    )
    conn.commit()
    cursor.close()
    conn.close()

# ------------------------
# FUNCIONES
# ------------------------

def get_funciones_filtradas(fecha=None):
    try:
        conn = get_connection()
        cursor = conn.cursor()

        query = "SELECT * FROM FUNCION WHERE 1=1"
        params = {}

        if fecha:
            query += " AND TRUNC(FECHA_HORA) = TO_DATE(:fecha, 'YYYY-MM-DD')"
            params['fecha'] = fecha.strip()

        cursor.execute(query, params)
        rows = cursor.fetchall()
        columns = [col[0].lower() for col in cursor.description]

        funciones = []
        for row in rows:
            item = {}
            for index, col in enumerate(columns):
                val = row[index]
                if isinstance(val, datetime.datetime):
                    val = val.strftime('%Y-%m-%d %H:%M:%S')
                item[col] = val

            # Subselect: obtener detalles de la película
            pelicula_id = item.get("id_pelicula")
            cursor.execute("""
                SELECT TITULO, CLASIFICACION, DURACION_MINUTOS
                FROM PELICULA
                WHERE ID_PELICULA = :id
            """, [pelicula_id])
            pelicula_info = cursor.fetchone()
            if pelicula_info:
                item["pelicula"] = {
                    "titulo": pelicula_info[0],
                    "clasificacion": pelicula_info[1],
                    "duracion_minutos": pelicula_info[2]
                }
            else:
                item["pelicula"] = None

            funciones.append(item)

        cursor.close()
        conn.close()
        return funciones

    except Exception as e:
        LOGGER.error(f"Error al filtrar funciones: {e}")
        return {"error": str(e)}


# ------------------------
# SNACKS
# ------------------------

def get_all_snacks():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM SNACK WHERE STOCK > 0")
    rows = cursor.fetchall()
    columns = [col[0].lower() for col in cursor.description]
    cursor.close()
    conn.close()
    return [dict(zip(columns, row)) for row in rows]

# ------------------------
# CONSULTAS AVANZADAS
# ------------------------

def top_peliculas_por_ventas():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT p.TITULO, SUM(v.TOTAL) AS INGRESO_TOTAL
        FROM VENTA v
        JOIN BOLETO b ON v.ID_VENTA = b.ID_VENTA
        JOIN FUNCION f ON b.ID_FUNCION = f.ID_FUNCION
        JOIN PELICULA p ON f.ID_PELICULA = p.ID_PELICULA
        GROUP BY p.TITULO
        ORDER BY INGRESO_TOTAL DESC
        FETCH FIRST 5 ROWS ONLY
    """)
    rows = cursor.fetchall()
    columns = [col[0].lower() for col in cursor.description]
    cursor.close()
    conn.close()
    return [dict(zip(columns, row)) for row in rows]

def get_salas_inactivas():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT s.ID_SALA, s.NOMBRE
        FROM SALA s
        LEFT JOIN FUNCION f ON s.ID_SALA = f.ID_SALA
        WHERE f.ID_FUNCION IS NULL
    """)
    rows = cursor.fetchall()
    columns = [col[0].lower() for col in cursor.description]
    cursor.close()
    conn.close()
    return [dict(zip(columns, row)) for row in rows]

def get_generos():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT DISTINCT CATEGORIA
        FROM GENERO
    """)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return [r[0] for r in rows]
def get_snacks_mas_vendidos():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT s.NOMBRE, SUM(vs.CANTIDAD) AS TOTAL_VENDIDOS
        FROM VENTA_SNACK vs
        JOIN SNACK s ON vs.ID_SNACK = s.ID_SNACK
        GROUP BY s.NOMBRE
        ORDER BY TOTAL_VENDIDOS DESC
        FETCH FIRST 5 ROWS ONLY
    """)
    rows = cursor.fetchall()
    columns = [col[0].lower() for col in cursor.description]
    cursor.close()
    conn.close()
    return [dict(zip(columns, row)) for row in rows]

def get_clientes_top():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT c.ID_PERSONA, p.NOMBRE, p.APELLIDO, SUM(v.TOTAL) AS TOTAL_GASTADO
        FROM CLIENTE c
        JOIN PERSONA p ON c.ID_PERSONA = p.ID_PERSONA
        JOIN VENTA v ON c.ID_PERSONA = v.ID_PERSONA
        GROUP BY c.ID_PERSONA, p.NOMBRE, p.APELLIDO
        ORDER BY TOTAL_GASTADO DESC
        FETCH FIRST 5 ROWS ONLY
    """)
    rows = cursor.fetchall()
    columns = [col[0].lower() for col in cursor.description]
    cursor.close()
    conn.close()
    return [dict(zip(columns, row)) for row in rows]




def aplicar_descuento(cliente_id: int, precio:float):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        query = """
            SELECT tc.DESCUENTO_PORCENTAJE, c.DESCUENTO_PERSONALIZADO
            FROM CLIENTE c
            JOIN TIPO_CLIENTE tc ON c.ID_TIPO_CLIENTE = tc.ID_TIPO_CLIENTE
            WHERE c.ID_PERSONA = :id
        """
        cursor.execute(query, [cliente_id])
        row = cursor.fetchone()
        if row:
            tipo_descuento = row[0] or 0
            personal = row[1] or 0
            descuento_total = tipo_descuento + personal
            return precio * (1 - descuento_total / 100)
        return precio
    except Exception as e:
        LOGGER.error(f"Error aplicando descuento: {e}")
        return "Error aplicando descuento"

def comprar_boleto(cliente_id: int, funcion_id: int, asiento_id: int, tipo_boleto: str, metodo_pago:str, empleado_id:int):
    try:
        conn = get_connection()
        cursor = conn.cursor()

        # Verificar si el asiento está ocupado
        cursor.execute("SELECT OCUPADO FROM ASIENTO WHERE ID_ASIENTO = :id", [asiento_id])
        ocupado = cursor.fetchone()
        print("ocupado ???", ocupado)
        if not ocupado or ocupado[0] == 1:
            return "El asiento ya está ocupado"

        # Obtener precio base de la función
        cursor.execute("SELECT PRECIO_BASE FROM FUNCION WHERE ID_FUNCION = :id", [funcion_id])
        precio = cursor.fetchone()
        print("precio", precio)
        if not precio:
            return "Función no encontrada"
        
        precio_desc = aplicar_descuento(cliente_id, precio[0])
        print("precio desc", precio_desc)
        # Crear venta
        now = datetime.datetime.now()
        cursor.execute("SELECT NVL(MAX(ID_VENTA), 0)+1 FROM VENTA")
        nueva_venta_id:int = cursor.fetchone()[0]
        print("nnueva venta", nueva_venta_id)
        
        cursor.execute("""
            INSERT INTO VENTA (ID_VENTA, ID_PERSONA, ID_EMPLEADO, FECHA, TOTAL, METODO_PAGO, ESTADO)
            VALUES (:1, :2, :3, :4, :5,:6, 'COMPLETADO')
        """, [nueva_venta_id, cliente_id,empleado_id, now, precio_desc, metodo_pago])
        print("venta insertada")
            
        # Crear boleto
        cursor.execute("SELECT NVL(MAX(ID_BOLETO), 0)+1 FROM BOLETO")
        boleto_id:int = cursor.fetchone()[0]
        print("boletod id??", boleto_id)
        print("boleto_id, funcion_id, nueva_venta_id, asiento_id, tipo_boleto, precio_desc", type(boleto_id), type(funcion_id), type(nueva_venta_id), type(asiento_id), type(tipo_boleto), type(precio_desc))
        cursor.execute("""
            INSERT INTO BOLETO (ID_BOLETO, ID_FUNCION, ID_VENTA, ID_ASIENTO, TIPO_BOLETO, PRECIO, ESTADO)
            VALUES (:1, :2, :3, :4, :5, :6, '1')
        """, [boleto_id, funcion_id, nueva_venta_id, asiento_id, tipo_boleto, precio_desc])

        # Marcar asiento como ocupado
        cursor.execute("UPDATE ASIENTO SET OCUPADO = 1 WHERE ID_ASIENTO = :id", [asiento_id])
        print("se marco el asiento???")
        conn.commit()
        return {"venta_id": nueva_venta_id, "boleto_id": boleto_id, "precio_pagado": precio_desc}
    except Exception as e:
        conn.rollback()
        LOGGER.error(f"Error al comprar boleto: {e}")

def comprar_snack(cliente_id: int, snack_id: int, cantidad: int, empleado_id: int) -> dict:
    try:
        conn = get_connection()
        cursor = conn.cursor()

        # Verificar stock
        cursor.execute("SELECT PRECIO, STOCK FROM SNACK WHERE ID_SNACK = :id", [snack_id])
        row = cursor.fetchone()
        if not row:
            return"Snack no encontrado"
        
        precio_unitario, stock = row

        if stock < cantidad:
            return "Stock insuficiente"

        # Calcular total y descuento
        total_sin_desc = precio_unitario * cantidad
        total_con_desc = aplicar_descuento(cliente_id, total_sin_desc)

        # Crear venta
        now = datetime.datetime.now()
        cursor.execute("SELECT NVL(MAX(ID_VENTA), 0)+1 FROM VENTA")
        nueva_venta_id = cursor.fetchone()[0]
        cursor.execute("""
            INSERT INTO VENTA (ID_VENTA, ID_PERSONA, FECHA, TOTAL, ESTADO, METODO_PAGO, ID_EMPLEADO)
            VALUES (:1, :2, :3, :4, 'COMPLETADO', 'EFECTIVO', :5)
        """, [nueva_venta_id, cliente_id, now, total_con_desc, empleado_id]) 

        # Insertar detalle de snack
        cursor.execute("""
            INSERT INTO VENTA_SNACK (ID_VENTA, ID_SNACK, CANTIDAD, PRECIO_UNITARIO)
            VALUES (:1, :2, :3, :4)
        """, [nueva_venta_id, snack_id, cantidad, precio_unitario])

        # Actualizar stock
        cursor.execute("UPDATE SNACK SET STOCK = STOCK - :1 WHERE ID_SNACK = :2", [cantidad, snack_id])

        conn.commit()
        return {"venta_id": nueva_venta_id, "total_pagado": total_con_desc, "snack": snack_id}
    except Exception as e:
        conn.rollback()
        LOGGER.error(f"Error en compra de snack: {e}")
        return "Error en compra de snack"

def registrar_cliente(
    nombre: str,
    apellido: str,
    documento: str,
    email: str,
    telefono: str,
    fecha_nacimiento: str,
    id_tipo_cliente: int,
    descuento: float = 0.0,
    observacion: str = "",
    id_persona: int = None
):
    try:
        conn = get_connection()
        cursor = conn.cursor()

        if id_persona is None:
            cursor.execute("SELECT ID_PERSONA FROM PERSONA WHERE DOCUMENTO = :1", [documento])
            existing = cursor.fetchone()

            if existing:
                return {"error": "Ya existe una persona registrada con ese documento"}

            cursor.execute("""
                INSERT INTO PERSONA (NOMBRE, APELLIDO, DOCUMENTO, EMAIL, TELEFONO, FECHA_NACIMIENTO)
                VALUES (:1, :2, :3, :4, :5, TO_DATE(:6, 'YYYY-MM-DD'))
            """, [nombre, apellido, documento, email, telefono, fecha_nacimiento])

            cursor.execute("SELECT ID_PERSONA FROM PERSONA WHERE DOCUMENTO = :1", [documento])
            id_persona = cursor.fetchone()[0]

            cursor.execute("""
                INSERT INTO CLIENTE (
                    ID_PERSONA, ID_TIPO_CLIENTE, FECHA_REGISTRO,
                    DESCUENTO_PERSONALIZADO, OBSERVACIONES_PERSONALIZADAS
                ) VALUES (:1, :2, SYSDATE, :3, :4)
            """, [id_persona, id_tipo_cliente, descuento, observacion])

        else:
            cursor.execute("""
                UPDATE PERSONA SET
                    NOMBRE = :1,
                    APELLIDO = :2,
                    DOCUMENTO = :3,
                    EMAIL = :4,
                    TELEFONO = :5,
                    FECHA_NACIMIENTO = TO_DATE(:6, 'YYYY-MM-DD')
                WHERE ID_PERSONA = :7
            """, [nombre, apellido, documento, email, telefono, fecha_nacimiento, id_persona])

            cursor.execute("""
                UPDATE CLIENTE SET
                    ID_TIPO_CLIENTE = :1,
                    DESCUENTO_PERSONALIZADO = :2,
                    OBSERVACIONES_PERSONALIZADAS = :3
                WHERE ID_PERSONA = :4
            """, [id_tipo_cliente, descuento, observacion, id_persona])

        conn.commit()
        return {"mensaje": "Cliente registrado o actualizado con éxito"}

    except Exception as e:
        conn.rollback()
        LOGGER.error(f"Error en registrar_cliente: {e}")
        return {"error": "Error registrando cliente"}

def registrar_empleado(
    nombre: str,
    apellido: str,
    documento: str,
    email: str,
    telefono: str,
    fecha_nacimiento: str,
    id_cargo: int,
    departamento: str,
    horario: str,
    salario: int = 0,
    id_persona: int = None
):
    try:
        conn = get_connection()
        cursor = conn.cursor()

        if id_persona is None:
            cursor.execute("SELECT ID_PERSONA FROM PERSONA WHERE DOCUMENTO = :1", [documento])
            existing = cursor.fetchone()

            if existing:
                return {"error": "Ya existe una persona registrada con ese documento"}

            cursor.execute("""
                INSERT INTO PERSONA (NOMBRE, APELLIDO, DOCUMENTO, EMAIL, TELEFONO, FECHA_NACIMIENTO)
                VALUES (:1, :2, :3, :4, :5, TO_DATE(:6, 'YYYY-MM-DD'))
            """, [nombre, apellido, documento, email, telefono, fecha_nacimiento])

            cursor.execute("SELECT ID_PERSONA FROM PERSONA WHERE DOCUMENTO = :1", [documento])
            id_persona = cursor.fetchone()[0]

            cursor.execute("""
                INSERT INTO EMPLEADO (
                    ID_PERSONA, ID_CARGO, fecha_contratacion,
                    DEPARTAMENTO, SALARIO, HORARIO
                ) VALUES (:1, :2, SYSDATE, :3, :4, :5)
            """, [id_persona, id_cargo, departamento, salario, horario])

        else:
            cursor.execute("""
                UPDATE PERSONA SET
                    NOMBRE = :1,
                    APELLIDO = :2,
                    DOCUMENTO = :3,
                    EMAIL = :4,
                    TELEFONO = :5,
                    FECHA_NACIMIENTO = TO_DATE(:6, 'YYYY-MM-DD')
                WHERE ID_PERSONA = :7
            """, [nombre, apellido, documento, email, telefono, fecha_nacimiento, id_persona])

            cursor.execute("""
                UPDATE EMPLEADO SET
                    ID_CARGO = :1, 
                    DEPARTAMENTO = :2, SALARIO = :3, HORARIO = :4
                WHERE ID_PERSONA = :5
            """, [id_cargo, departamento, salario, horario, id_persona])

        conn.commit()
        return {"mensaje": "Empleado registrado o actualizado con éxito"}

    except Exception as e:
        conn.rollback()
        LOGGER.error(f"Error en registrar_empleado: {e}")
        return {"error": "Error registrando empleado"}



# Consultar disponibilidad de asientos para una función
def consultar_asientos_disponibles(funcion_id: int):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT a.ID_ASIENTO, a.FILA, a.NUMERO, a.TIPO, a.OCUPADO
            FROM ASIENTO a
            JOIN FUNCION f ON a.ID_SALA = f.ID_SALA
            WHERE f.ID_FUNCION = :1
        """, [funcion_id])

        asientos = [
            {
                "id_asiento": row[0],
                "fila": row[1],
                "numero": row[2],
                "tipo": row[3],
                "ocupado": bool(row[4])
            } for row in cursor.fetchall()
        ]
        return asientos
    except Exception as e:
        LOGGER.error(f"Error consultando asientos: {e}")
        return "Error consultando asientos"

# Obtener funciones activas de una película
def funciones_por_pelicula(pelicula_id: int):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT f.ID_FUNCION, f.FECHA_HORA, f.FORMATO, f.IDIOMA, s.NOMBRE as SALA, s.CAPACIDAD as CAPACIDAD
            FROM FUNCION f
            JOIN SALA s ON f.ID_SALA = s.ID_SALA
            WHERE f.ID_PELICULA = :1 AND f.ACTIVA = 1
            ORDER BY f.FECHA_HORA
        """, [pelicula_id])

        funciones = [
            {
                "id_funcion": row[0],
                "fecha_hora": row[1],
                "formato": row[2],
                "idioma": row[3],
                "sala": row[4],
                "capacidad": row[5],
            } for row in cursor.fetchall()
        ]
        return funciones
    except Exception as e:
        LOGGER.error(f"Error funciones_por_pelicula: {e}")
        return "Error obteniendo funciones"

# Controlar stock mínimo de snacks (alertas)
def obtener_snacks_bajo_stock():
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT ID_SNACK, NOMBRE, STOCK, STOCK_MINIMO FROM SNACK WHERE STOCK <= STOCK_MINIMO")
        snacks = [
            {
                "id": row[0],
                "nombre": row[1],
                "stock": row[2],
                "minimo": row[3],
            } for row in cursor.fetchall()
        ]
        return snacks
    except Exception as e:
        LOGGER.error(f"Error obteniendo snacks bajo stock: {e}")
        return "Error consultando snacks bajo stock"



def get_info_cliente_por_documento(documento: str):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT p.ID_PERSONA, p.NOMBRE, p.APELLIDO, p.DOCUMENTO, p.EMAIL, p.TELEFONO, TO_CHAR(p.FECHA_NACIMIENTO, 'YYYY-MM-DD') as FECHA_NACIMIENTO,
                   c.ID_TIPO_CLIENTE, TO_CHAR(c.FECHA_REGISTRO, 'YYYY-MM-DD HH24:MI:SS') as FECHA_REGISTRO, 
                   c.DESCUENTO_PERSONALIZADO, c.OBSERVACIONES_PERSONALIZADAS
            FROM PERSONA p
            JOIN CLIENTE c ON p.ID_PERSONA = c.ID_PERSONA
            WHERE p.DOCUMENTO = :documento
        """, [documento])

        row = cursor.fetchone()
        if row:
            observaciones = row[10].read() if row[10] else None
            return {
                "id_persona": row[0],
                "nombre": row[1],
                "apellido": row[2],
                "documento": row[3],
                "email": row[4],
                "telefono": row[5],
                "fecha_nacimiento": row[6],
                "id_tipo_cliente": row[7],
                "fecha_registro": row[8],
                "descuento_personalizado": row[9],
                "observaciones_personalizadas": observaciones
            }
        return None
    except Exception as e:
        LOGGER.error(f"Error consultando cliente por documento: {e}")
        return None

def get_info_empleado_por_documento(documento: str):
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT p.ID_PERSONA, p.NOMBRE, p.APELLIDO, p.DOCUMENTO, p.EMAIL, p.TELEFONO, TO_CHAR(p.FECHA_NACIMIENTO, 'YYYY-MM-DD') as FECHA_NACIMIENTO,
                       e.ID_CARGO, TO_CHAR(e.FECHA_CONTRATACION, 'YYYY-MM-DD') as FECHA_CONTRATACION, e.DEPARTAMENTO, e.SALARIO, e.HORARIO
                FROM PERSONA p
                JOIN EMPLEADO e ON p.ID_PERSONA = e.ID_PERSONA
                WHERE p.DOCUMENTO = :documento
            """, [documento])

            row = cursor.fetchone()
            if row:
                return {
                    "id_persona": row[0],
                    "nombre": row[1],
                    "apellido": row[2],
                    "documento": row[3],
                    "email": row[4],
                    "telefono": row[5],
                    "fecha_nacimiento": row[6],
                    "id_cargo": row[7],
                    "fecha_contratacion": row[8],
                    "departamento": row[9],
                    "salario": row[10],
                    "horario": row[11]
                }
            return None
        except Exception as e:
            LOGGER.error(f"Error consultando empleado por documento: {e}")
            return None

        
def get_cajero(documento: str):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT p.ID_PERSONA, p.NOMBRE, p.APELLIDO, p.DOCUMENTO, p.EMAIL, p.TELEFONO, TO_CHAR(p.FECHA_NACIMIENTO, 'YYYY-MM-DD') as FECHA_NACIMIENTO, 'YYYY-MM-DD HH24:MI:SS') as FECHA_REGISTRO
            FROM PERSONA p
            JOIN EMPLEADO e ON p.ID_PERSONA = e.ID_PERSONA
            WHERE p.DOCUMENTO = :documento AND e.ID_CARGO = 3
        """, [documento])

        row = cursor.fetchone()
        if row:
            return {
                "id_persona": row[0],
                "nombre": row[1],
                "apellido": row[2],
                "documento": row[3]
            }
        return None
    except Exception as e:
        LOGGER.error(f"Error consultando cliente por documento: {e}")
        return None


def get_pelicula_detalle(id_pelicula: int):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT ID_PELICULA, TITULO, CLASIFICACION, DURACION_MINUTOS, FECHA_ESTRENO, SINOPSIS, DIRECTOR, ACTIVA
            FROM PELICULA
            WHERE ID_PELICULA = :id
        """, [id_pelicula])
        row = cursor.fetchone()
        if row:
            return {
                "id_pelicula": row[0],
                "titulo": row[1],
                "clasificacion": row[2],
                "duracion_minutos": row[3],
                "fecha_estreno": row[4].strftime('%Y-%m-%d') if row[4] else None,
                "sinopsis": row[5].read() if row[5] else None,
                "director": row[6],
                "activa": row[7]
            }
        return None
    except Exception as e:
        LOGGER.error(f"Error obteniendo detalle de película: {e}")
        return {"error": str(e)}

def insertar_snack(nombre: str, categoria: str, precio: float, stock: int, stock_minimo: int):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT NVL(MAX(ID_SNACK), 0) + 1 FROM SNACK")
        new_id = cursor.fetchone()[0]
        cursor.execute("""
            INSERT INTO SNACK (ID_SNACK, NOMBRE, CATEGORIA, PRECIO, STOCK, STOCK_MINIMO)
            VALUES (:1, :2, :3, :4, :5, :6)
        """, [new_id, nombre, categoria, precio, stock, stock_minimo])
        conn.commit()
        return {"mensaje": "Snack ingresado exitosamente", "id_snack": new_id}
    except Exception as e:
        conn.rollback()
        LOGGER.error(f"Error insertando snack: {e}")
        return {"error": str(e)}

def get_promociones():
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT ID_PROMOCION, NOMBRE, DESCUENTO, FECHA_INICIO, FECHA_FIN FROM PROMOCION")
        rows = cursor.fetchall()
        promociones = []
        for row in rows:
            promociones.append({
                "id_promocion": row[0],
                "nombre": row[1],
                "descuento": row[2],
                "fecha_inicio": row[3].strftime('%Y-%m-%d') if row[3] else None,
                "fecha_fin": row[4].strftime('%Y-%m-%d') if row[4] else None,
            })
        return promociones
    except Exception as e:
        LOGGER.error(f"Error obteniendo promociones: {e}")
        return {"error": str(e)}

def get_factura_detalle(id_factura: int):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT f.ID_FACTURA, f.ID_VENTA, f.NUMERO, f.FECHA, v.TOTAL, v.METODO_PAGO
            FROM FACTURA f
            JOIN VENTA v ON f.ID_VENTA = v.ID_VENTA
            WHERE f.ID_FACTURA = :id
        """, [id_factura])
        row = cursor.fetchone()
        if row:
            return {
                "id_factura": row[0],
                "id_venta": row[1],
                "numero": row[2],
                "fecha": row[3].strftime('%Y-%m-%d %H:%M:%S'),
                "total": row[4],
                "metodo_pago": row[5]
            }
        return None
    except Exception as e:
        LOGGER.error(f"Error obteniendo factura: {e}")
        return {"error": str(e)}

def get_peliculas_por_genero(genero: str):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT ID_PELICULA, TITULO, DURACION_MINUTOS, CLASIFICACION
            FROM PELICULA
            WHERE LOWER(CLASIFICACION) = LOWER(:genero)
        """, [genero])
        rows = cursor.fetchall()
        peliculas = []
        for row in rows:
            peliculas.append({
                "id": row[0],
                "titulo": row[1],
                "duracion": row[2],
                "clasificacion": row[3]
            })
        return peliculas
    except Exception as e:
        LOGGER.error(f"Error obteniendo películas por género: {e}")
        return {"error": str(e)}


def get_all_ventas():
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT ID_VENTA, ID_PERSONA, TO_CHAR(FECHA, 'YYYY-MM-DD HH24:MI:SS') AS FECHA, TOTAL, ESTADO, METODO_PAGO
            FROM VENTA
        """)
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        return [
            {
                "id": r[0],
                "id_persona": r[1],
                "fecha": r[2],
                "total": r[3],
                "estado": r[4],
                "metodo_pago": r[5]
            } for r in rows
        ]
    except Exception as e:
        LOGGER.error(f"Error al obtener ventas: {e}")
        return {"error": str(e)}
    

def get_all_salas():
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT ID_SALA, NOMBRE, CAPACIDAD, TIPO FROM SALA")
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        return [
            {
                "id": r[0],
                "nombre": r[1],
                "capacidad": r[2],
                "tipo": r[3]
            } for r in rows
        ]
    except Exception as e:
        LOGGER.error(f"Error al obtener salas: {e}")
        return {"error": str(e)}



def get_all_facturas():
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT ID_FACTURA, ID_VENTA, NUMERO, TO_CHAR(FECHA, 'YYYY-MM-DD HH24:MI:SS') AS FECHA FROM FACTURA")
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        return [
            {
                "id_factura": r[0],
                "id_venta": r[1],
                "numero": r[2],
                "fecha": r[3]
            } for r in rows
        ]
    except Exception as e:
        LOGGER.error(f"Error al obtener facturas: {e}")
        return {"error": str(e)}