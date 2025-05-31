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
    cursor.execute("""SELECT DISTINCT *
        FROM CARGO""")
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

def comprar_boleto(cliente_id: int, funcion_id: int, asiento_id: int, tipo_boleto: str, metodo_pago: str, empleado_id: int):
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT OCUPADO FROM ASIENTO WHERE ID_ASIENTO = :id", [asiento_id])
        ocupado = cursor.fetchone()
        if not ocupado or ocupado[0] == 1:
            return "El asiento ya está ocupado"

        cursor.execute("SELECT PRECIO_BASE FROM FUNCION WHERE ID_FUNCION = :id", [funcion_id])
        precio = cursor.fetchone()
        if not precio:
            return "Función no encontrada"
        
        precio_desc = aplicar_descuento(cliente_id, precio[0])
        
        # Generar nuevo ID de venta
        cursor.execute("SELECT NVL(MAX(ID_VENTA), 0)+1 FROM VENTA")
        nueva_venta_id = cursor.fetchone()[0]

        now = datetime.datetime.now()

        # Insertar la venta incluyendo el ID_EMPLEADO
        cursor.execute("""
            INSERT INTO VENTA (ID_VENTA, ID_PERSONA, FECHA, TOTAL, METODO_PAGO, ESTADO, ID_EMPLEADO)
            VALUES (:1, :2, :3, :4, :5, 'COMPLETADO', :6)
        """, [nueva_venta_id, cliente_id, now, precio_desc, metodo_pago, empleado_id])

        # Obtener nuevo ID de boleto
        cursor.execute("SELECT NVL(MAX(ID_BOLETO), 0)+1 FROM BOLETO")
        boleto_id = cursor.fetchone()[0]

        # Insertar el boleto
        cursor.execute("""
            INSERT INTO BOLETO (ID_BOLETO, ID_FUNCION, ID_VENTA, ID_ASIENTO, TIPO_BOLETO, PRECIO, ESTADO)
            VALUES (:1, :2, :3, :4, :5, :6, '1')
        """, [boleto_id, funcion_id, nueva_venta_id, asiento_id, tipo_boleto, precio_desc])

        # Marcar asiento como ocupado
        cursor.execute("UPDATE ASIENTO SET OCUPADO = 1 WHERE ID_ASIENTO = :id", [asiento_id])

        conn.commit()

        return {
            "venta_id": nueva_venta_id,
            "boleto_id": boleto_id,
            "precio_pagado": precio_desc
        }

    except Exception as e:
        conn.rollback()
        LOGGER.error(f"Error al comprar boleto: {e}")
        return f"Error: {str(e)}"

def comprar_snack(cliente_id: int, snack_id: int, cantidad: int, metodo_pago: str, id_empleado: int) -> dict:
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
            VALUES (:1, :2, :3, :4, 'COMPLETADO', :5, :6)
        """, [nueva_venta_id, cliente_id, now, total_con_desc, metodo_pago, id_empleado])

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

# Registrar nuevo cliente (o actualizar datos si ya existe)
def registrar_cliente(data):
    try:
        conn = get_connection()
        cursor = conn.cursor()

        persona = data["persona"]
        tipo_cliente = data["id_tipo_cliente"]
        descuento = data.get("descuento", 0.0)
        observacion = data.get("observacion", "")

        # Generar nuevo ID_PERSONA
        cursor.execute("SELECT NVL(MAX(ID_PERSONA), 0) + 1 FROM PERSONA")
        id_persona = cursor.fetchone()[0]

        # Insertar persona
        cursor.execute("""
            INSERT INTO PERSONA (ID_PERSONA, NOMBRE, APELLIDO, DOCUMENTO, EMAIL, TELEFONO, FECHA_NACIMIENTO, ACTIVO)
            VALUES (:1, :2, :3, :4, :5, :6, TO_DATE(:7, 'YYYY-MM-DD'), :8)
        """, [
            id_persona,
            persona["nombre"],
            persona["apellido"],
            persona["documento"],
            persona.get("email"),
            persona.get("telefono"),
            persona["fecha_nacimiento"],
            1
        ])

        # Verificar si ya existe en CLIENTE
        cursor.execute("SELECT COUNT(*) FROM CLIENTE WHERE ID_PERSONA = :1", [id_persona])
        existe = cursor.fetchone()[0]

        if existe:
            cursor.execute("""
                UPDATE CLIENTE 
                SET ID_TIPO_CLIENTE = :1, DESCUENTO_PERSONALIZADO = :2, OBSERVACIONES_PERSONALIZADAS = :3
                WHERE ID_PERSONA = :4
            """, [tipo_cliente, descuento, observacion, id_persona])
        else:
            cursor.execute("""
                INSERT INTO CLIENTE (ID_PERSONA, ID_TIPO_CLIENTE, FECHA_REGISTRO, DESCUENTO_PERSONALIZADO, OBSERVACIONES_PERSONALIZADAS)
                VALUES (:1, :2, :3, :4, :5)
            """, [id_persona, tipo_cliente, datetime.datetime.now(), descuento, observacion])

        conn.commit()
        return {"mensaje": "Cliente registrado o actualizado con éxito", "id_persona": id_persona}

    except Exception as e:
        conn.rollback()
        LOGGER.error(f"Error en registrar_cliente: {e}")
        return {"error": str(e)}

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
                # "ocupado": bool(row[4])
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
            SELECT f.ID_FUNCION, f.FECHA_HORA, f.FORMATO, f.IDIOMA, s.NOMBRE as SALA
            FROM FUNCION f
            JOIN SALA s ON f.ID_SALA = s.ID_SALA
            JOIN PELICULA p ON f.ID_PELICULA = p.ID_PELICULA
            WHERE f.ID_PELICULA = :1 AND f.ACTIVA = 1 AND f.FECHA_HORA > SYSDATE AND f.FECHA_HORA > p.FECHA_ESTRENO
            ORDER BY f.FECHA_HORA
        """, [pelicula_id])

        funciones = [
            {
                "id_funcion": row[0],
                "fecha_hora": row[1],
                "formato": row[2],
                "idioma": row[3],
                "sala": row[4],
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

def actualizar_datos_cliente(cliente: dict):
    try:
        print("dataaaaa",cliente)
        conn = get_connection()
        cursor = conn.cursor()

        # Obtener ID_PERSONA si solo viene DOCUMENTO
        if "id_persona" not in cliente or not cliente["id_persona"]:
            cursor.execute("SELECT ID_PERSONA FROM PERSONA WHERE DOCUMENTO = :doc", [cliente["documento"]])
            result = cursor.fetchone()
            if not result:
                return {"error": "Cliente no encontrado por documento"}
            cliente["id_persona"] = result[0]

        # Actualiza PERSONA con campos opcionales
        persona_update = []
        persona_params = []
        for campo in ["nombre", "apellido", "documento", "email", "telefono", "fecha_nacimiento"]:
            if campo in cliente:
                if campo == "fecha_nacimiento":
                    persona_update.append(f"FECHA_NACIMIENTO = TO_DATE(:{len(persona_params)+1}, 'YYYY-MM-DD')")
                else:
                    persona_update.append(f"{campo.upper()} = :{len(persona_params)+1}")
                persona_params.append(cliente[campo])

        if persona_update:
            sql = f"UPDATE PERSONA SET {', '.join(persona_update)} WHERE ID_PERSONA = :{len(persona_params)+1}"
            persona_params.append(cliente["id_persona"])
            cursor.execute(sql, persona_params)

        # Actualiza CLIENTE con campos opcionales
        cliente_update = []
        cliente_params = []
        for campo in ["id_tipo_cliente", "descuento_personalizado", "observaciones_personalizadas"]:
            if campo in cliente:
                cliente_update.append(f"{campo.upper()} = :{len(cliente_params)+1}")
                cliente_params.append(cliente[campo])

        if cliente_update:
            sql = f"UPDATE CLIENTE SET {', '.join(cliente_update)} WHERE ID_PERSONA = :{len(cliente_params)+1}"
            cliente_params.append(cliente["id_persona"])
            cursor.execute(sql, cliente_params)

        conn.commit()
        return {"mensaje": "Datos del cliente actualizados correctamente."}
    except Exception as e:
        conn.rollback()
        LOGGER.error(f"Error actualizando datos del cliente: {e}")
        return {"error": str(e)}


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
    

def crear_empleado(data):
    try:
        conn = get_connection()
        cursor = conn.cursor()

        persona = data["persona"]

        # Obtener nuevo ID_PERSONA
        cursor.execute("SELECT NVL(MAX(ID_PERSONA), 0) + 1 FROM PERSONA")
        id_persona = cursor.fetchone()[0]

        # Insertar en PERSONA
        cursor.execute("""
            INSERT INTO PERSONA (ID_PERSONA, NOMBRE, APELLIDO, DOCUMENTO, EMAIL, TELEFONO, FECHA_NACIMIENTO, ACTIVO)
            VALUES (:1, :2, :3, :4, :5, :6, TO_DATE(:7, 'YYYY-MM-DD'), :8)
        """, [
            id_persona,
            persona["nombre"],
            persona["apellido"],
            persona["documento"],
            persona.get("email"),
            persona.get("telefono"),
            persona["fecha_nacimiento"],
            1
        ])

        fecha_contratacion = datetime.datetime.now().strftime('%Y-%m-%d')

        # Insertar en EMPLEADO
        cursor.execute("""
            INSERT INTO EMPLEADO (ID_PERSONA, ID_CARGO, FECHA_CONTRATACION, DEPARTAMENTO, SALARIO, HORARIO)
            VALUES (:1, :2, TO_DATE(:3, 'YYYY-MM-DD'), :4, :5, :6)
        """, [
            id_persona,
            data["id_cargo"],
            fecha_contratacion,
            data.get("departamento"),
            data.get("salario"),
            data.get("horario")
        ])

        conn.commit()
        return {"mensaje": "Empleado creado correctamente", "id_persona": id_persona}

    except Exception as e:
        conn.rollback()
        LOGGER.error(f"Error al crear empleado completo: {e}")
        return {"error": str(e)}

def actualizar_empleado(data: dict):
    try:
        conn = get_connection()
        cursor = conn.cursor()

        id_persona = data.get("id_persona")
        if not id_persona:
            return {"error": "Falta el campo id_persona"}

        # Actualizar PERSONA si vienen datos
        persona = data.get("persona")
        if persona:
            update_fields = []
            params = []
            for campo in ["nombre", "apellido", "documento", "email", "telefono", "fecha_nacimiento"]:
                if campo in persona:
                    if campo == "fecha_nacimiento":
                        update_fields.append(f"{campo.upper()} = TO_DATE(:{len(params)+1}, 'YYYY-MM-DD')")
                    else:
                        update_fields.append(f"{campo.upper()} = :{len(params)+1}")
                    params.append(persona[campo])
            if update_fields:
                query = f"UPDATE PERSONA SET {', '.join(update_fields)} WHERE ID_PERSONA = :{len(params)+1}"
                params.append(id_persona)
                cursor.execute(query, params)

        # Actualizar EMPLEADO si vienen datos
        empleado_fields = []
        params = []
        for campo in ["id_cargo", "fecha_contratacion", "departamento", "salario", "horario"]:
            if campo in data:
                if campo == "fecha_contratacion":
                    empleado_fields.append(f"{campo.upper()} = TO_DATE(:{len(params)+1}, 'YYYY-MM-DD')")
                else:
                    empleado_fields.append(f"{campo.upper()} = :{len(params)+1}")
                params.append(data[campo])
        if empleado_fields:
            query = f"UPDATE EMPLEADO SET {', '.join(empleado_fields)} WHERE ID_PERSONA = :{len(params)+1}"
            params.append(id_persona)
            cursor.execute(query, params)

        conn.commit()
        return {"mensaje": "Empleado actualizado correctamente"}
    except Exception as e:
        conn.rollback()
        LOGGER.error(f"Error actualizando empleado: {e}")
        return {"error": str(e)}



def eliminar_empleado(id_persona):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM EMPLEADO WHERE ID_PERSONA = :id", [id_persona])
        conn.commit()
        return {"mensaje": f"Empleado con ID {id_persona} eliminado."}
    except Exception as e:
        conn.rollback()
        LOGGER.error(f"Error eliminando empleado: {e}")
        return {"error": str(e)}

def get_peliculas_funciones_rango():
    try:
        conn = get_connection()
        cursor = conn.cursor()
        hoy = datetime.datetime.now()
        fecha_fin = (hoy + datetime.timedelta(days=30)).strftime('%d-%m-%Y')
        hoy_str = hoy.strftime('%d-%m-%Y')
        cursor.execute("""
            SELECT DISTINCT p.TITULO, p.ID_PELICULA, p.DURACION_MINUTOS, p.CLASIFICACION
            FROM FUNCION f
            JOIN PELICULA p ON f.ID_PELICULA = p.ID_PELICULA
            WHERE TRUNC(f.FECHA_HORA) BETWEEN TO_DATE(:1, 'DD-MM-YYYY') AND TO_DATE(:2, 'DD-MM-YYYY')
            AND f.ACTIVA = 1 AND f.feCHA_HORA > p.FECHA_ESTRENO
        """, [hoy_str, fecha_fin])
        rows = cursor.fetchall()
        return [{"titulo": r[0], "id_pelicula": r[1], "duracion_minutos": r[2], "clasificacion": r[3]} for r in rows]
    except Exception as e:
        LOGGER.error(f"Error obteniendo funciones en rango: {e}")
        return {"error": str(e)}

def get_proximos_estrenos():
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT p.ID_PELICULA, p.TITULO, p.CLASIFICACION, p.DURACION_MINUTOS, p.FECHA_ESTRENO
            FROM PELICULA P WHERE p.FECHA_ESTRENO > SYSDATE
            AND p.ACTIVA = 1
        """)
        rows = cursor.fetchall()
        peliculas = []

        for row in rows:
            pelicula = {
                "id_pelicula": row[0],                      
                "titulo": row[1],
                "clasificacion": row[2],
                "duracion_minutos": row[3],
                "fecha_estreno": row[4].strftime('%Y-%m-%d') if row[4] else None
            }
            peliculas.append(pelicula)

        cursor.close()
        conn.close()
        return peliculas
    except Exception as e:
        LOGGER.error(f"Error obteniendo próximos estrenos: {e}")
        return {"error": str(e)}

def get_promocion_detalle(id_promocion):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT ID_PROMOCION, NOMBRE, TO_CHAR(FECHA_INICIO, 'YYYY-MM-DD'), TO_CHAR(FECHA_FIN, 'YYYY-MM-DD'), 
                   DESCUENTO, TIPO_APLICACION, ID_APLICADO
            FROM PROMOCION
            WHERE ID_PROMOCION = :id
        """, [id_promocion])
        row = cursor.fetchone()
        if row:
            return {
                "id_promocion": row[0],
                "nombre": row[1],
                "fecha_inicio": row[2],
                "fecha_fin": row[3],
                "descuento": row[4],
                "tipo_aplicacion": row[5],
                "id_aplicado": row[6]
            }
        return None
    except Exception as e:
        LOGGER.error(f"Error obteniendo detalle de promoción: {e}")
        return {"error": str(e)}

def eliminar_pelicula(id_pelicula):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM PELICULA WHERE ID_PELICULA = :id", [id_pelicula])
        conn.commit()
        return {"mensaje": f"Película con ID {id_pelicula} eliminada."}
    except Exception as e:
        conn.rollback()
        LOGGER.error(f"Error eliminando película: {e}")
        return {"error": str(e)}

def eliminar_funcion(id_funcion):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM FUNCION WHERE ID_FUNCION = :id", [id_funcion])
        conn.commit()
        return {"mensaje": f"Función con ID {id_funcion} eliminada."}
    except Exception as e:
        conn.rollback()
        LOGGER.error(f"Error eliminando función: {e}")
        return {"error": str(e)}

def consultar_empleado_por_documento(documento: str):
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT p.ID_PERSONA, p.NOMBRE, p.APELLIDO, p.DOCUMENTO, p.EMAIL, p.TELEFONO, 
                   TO_CHAR(p.FECHA_NACIMIENTO, 'YYYY-MM-DD'), p.ACTIVO,
                   e.ID_CARGO, TO_CHAR(e.FECHA_CONTRATACION, 'YYYY-MM-DD'), 
                   e.DEPARTAMENTO, e.SALARIO, e.HORARIO,
                   c.NOMBRE as CARGO
            FROM PERSONA p
            JOIN EMPLEADO e ON p.ID_PERSONA = e.ID_PERSONA
            JOIN CARGO c ON e.ID_CARGO = c.ID_CARGO
            WHERE p.DOCUMENTO = :doc
        """, {"doc": documento})

        row = cursor.fetchone()
        cursor.close()
        conn.close()

        if row:
            return {
                "id_persona": row[0],
                "nombre": row[1],
                "apellido": row[2],
                "documento": row[3],
                "email": row[4],
                "telefono": row[5],
                "fecha_nacimiento": row[6],
                "activo": row[7],
                "id_cargo": row[8],
                "fecha_contratacion": row[9],
                "departamento": row[10],
                "salario": row[11],
                "horario": row[12],
                "cargo": row[13]
            }
        else:
            return None

    except Exception as e:
        LOGGER.error(f"Error al consultar empleado por documento: {e}")
        return {"error": str(e)}
    
def get_cajero(documento: str):
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT p.ID_PERSONA, p.NOMBRE, p.APELLIDO, p.DOCUMENTO, p.EMAIL, p.TELEFONO, 
                   TO_CHAR(p.FECHA_NACIMIENTO, 'YYYY-MM-DD'), p.ACTIVO,
                   e.ID_CARGO, TO_CHAR(e.FECHA_CONTRATACION, 'YYYY-MM-DD'), 
                   e.DEPARTAMENTO, e.SALARIO, e.HORARIO,
                   c.NOMBRE as CARGO
            FROM PERSONA p
            JOIN EMPLEADO e ON p.ID_PERSONA = e.ID_PERSONA
            JOIN CARGO c ON e.ID_CARGO = c.ID_CARGO
            WHERE p.DOCUMENTO = :doc AND e.id_cargo = (SELECT ID_CARGO FROM CARGO WHERE NOMBRE = 'Cajero')
        """, {"doc": documento})

        row = cursor.fetchone()
        cursor.close()
        conn.close()

        if row:
            return {
                "id_persona": row[0],
                "nombre": row[1],
                "apellido": row[2],
                "documento": row[3],
                "email": row[4],
                "telefono": row[5],
                "fecha_nacimiento": row[6],
                "activo": row[7],
                "id_cargo": row[8],
                "fecha_contratacion": row[9],
                "departamento": row[10],
                "salario": row[11],
                "horario": row[12],
                "cargo": row[13]
            }
        else:
            return None

    except Exception as e:
        LOGGER.error(f"Error al consultar empleado por documento: {e}")
        return {"error": str(e)}
