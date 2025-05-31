from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from pydantic import BaseModel

# from app.models import Pelicula, Cliente
import logging

from app import db as oracle
# from app import models as model

# **************  MODELOS DE RESPUESTA/BODY

class Snack(BaseModel):
    id_snack: Optional[int] = None
    nombre: str
    categoria: str
    precio: float
    stock: int

class ConsultaDocumento(BaseModel):
    documento: str
    
class Cargo(BaseModel):
    id_cargo: Optional[int] = None
    nombre: str
    descripcion: Optional[str] = None
    activo: bool = True  

class ClienteActualizar(BaseModel):
    id_persona: int
    nombre: str
    apellido: str
    documento: str
    email: Optional[str] = None
    telefono: Optional[str] = None
    fecha_nacimiento: str  # YYYY-MM-DD
    id_tipo_cliente: int
    descuento_personalizado: float
    observaciones_personalizadas: Optional[str] = ""
    
class ClienteList(BaseModel):
    id_persona: int
    tipo_cliente: str
    documento: str
    nombre: str
    apellido: str
    documento: str
    email: Optional[str] = None
    telefono: Optional[str] = None
    
class EmpleadoList(BaseModel):
    id_persona: int
    nombre: str
    apellido: str
    documento: str
    cargo: str
    email: str
    telefono: str
    departamento: str
    
class TipoClientes(BaseModel):
    id_tipo_cliente: int
    nombre: str
    descuento_porcentaje: float

class FuncionID(BaseModel):
    funcion_id: int

class PeliculaID(BaseModel):
    pelicula_id: int

class BoletoCompra(BaseModel):
    cliente_id: int
    funcion_id: int
    asiento_id: int
    tipo_boleto: str
    metodo_pago:str
    empleado_id:int

class SnackCompra(BaseModel):
    cliente_id: int
    snack_id: int
    cantidad: int
    metodo_pago: str
    empleado_id: int

class Pelicula(BaseModel):
    titulo: str
    duracion_minutos: int
    clasificacion: str
    fecha_estreno: Optional[str] = None 
    id_pelicula: Optional[int] = None

class Sala(BaseModel):
    id: Optional[int] = None
    nombre: str
    capacidad: int
    tipo: str

class Empleado(BaseModel):
    id: int
    nombre: str
    apellido: str
    salario: float
    departamento: str
    
class EmpleadoList(BaseModel):
    id_persona: int
    nombre: str
    apellido: str
    documento: str
    cargo: str
    email: str
    telefono: str
    departamento: str

class Venta(BaseModel):
    id: int
    fecha: str
    total: float
    estado: str
    metodo_pago: str

class Factura(BaseModel):
    id_factura: int
    id_venta: int
    numero: str
    fecha: str

class SnackInput(BaseModel):
    nombre: str
    categoria: str
    precio: float
    stock: int
    stock_minimo: int

class SnackResponse(BaseModel):
    mensaje: str
    id_snack: int

class PromocionOut(BaseModel):
    id_promocion: int
    nombre: str
    descuento: int
    fecha_inicio: Optional[str]
    fecha_fin: Optional[str]


class PeliculaDetalle(BaseModel):
    id_pelicula: int
    titulo: str
    clasificacion: str
    duracion_minutos: int
    fecha_estreno: Optional[str]
    sinopsis: Optional[str]
    director: Optional[str]
    activa: int

class FacturaID(BaseModel):
    id_factura: int

class FacturaDetalle(BaseModel):
    id_factura: int
    id_venta: int
    numero: str
    fecha: str
    total: float
    metodo_pago: str

class GeneroInput(BaseModel):
    genero: str

class PersonaInput(BaseModel):
    nombre: str
    apellido: str
    documento: str
    email: Optional[str]
    telefono: Optional[str]
    fecha_nacimiento: str  # formato YYYY-MM-DD

class ClienteInput(BaseModel):
    persona: PersonaInput
    id_tipo_cliente: int
    descuento: Optional[float] = 0.0
    observacion: Optional[str] = ""

class EmpleadoInput(BaseModel):
    id_persona: Optional[int] = None  # ID opcional para actualizaciones
    persona: PersonaInput
    id_cargo: int  # Se usará nombre del cargo en lugar del ID
    departamento: Optional[str]
    salario: Optional[float]
    horario: Optional[str]

class EmpleadoOut(BaseModel):
    id: int
    nombre: str
    apellido: str
    salario: float
    departamento: Optional[str]

class FechaRango(BaseModel):
    fecha_inicio: str  # formato dd-mm-aaaa
    fecha_fin: str

class PromocionDetalle(BaseModel):
    id_promocion: int
    nombre: str
    fecha_inicio: str
    fecha_fin: str
    descuento: float
    tipo_aplicacion: str
    id_aplicado: Optional[int]


#  SE DECLARA LA CLASE PARA CREAR LOS ROUTERS
router = APIRouter()

# Configura logging
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger("CINEMA_BD_ROUTERS")


# ****************** Routers para sección PELICULA

@router.get("/peliculas", response_model=List[Pelicula], tags=["Pelicula"])
def listar_peliculas():
    try:
        peliculas = oracle.get_all_peliculas()
        return peliculas
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/peliculas_top", tags=["Pelicula"])
def peliculas_top():
    try:
        return oracle.top_peliculas_por_ventas()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
@router.get("/generos", response_model=list, tags=["Pelicula"])
def generos():
    try:
        return oracle.get_generos()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/detalle_pelicula", response_model=PeliculaDetalle, tags=["Pelicula"])
def detalle_pelicula(data: PeliculaID):
    try:
        result = oracle.get_pelicula_detalle(data.pelicula_id)
        if result:
            return result
        raise HTTPException(status_code=404, detail="Película no encontrada")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    

@router.post("/peliculas_por_genero", response_model=List[Pelicula], tags=["Pelicula"])
def peliculas_por_genero(data: GeneroInput):
    try:
        result = oracle.get_peliculas_por_genero(data.genero)
        if result:
            return result
        raise HTTPException(status_code=404, detail="Sin información")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/peliculas_funciones_activas", response_model=List[Pelicula], tags=["Pelicula"])
def peliculas_con_funciones():
    try:
        return oracle.get_peliculas_funciones_rango()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/proximos_estrenos", response_model=List[Pelicula], tags=["Pelicula"])
def proximos_estrenos():
    try:
        return oracle.get_proximos_estrenos()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/eliminar_pelicula", tags=["Pelicula"])
def eliminar_pelicula(id_pelicula: int):
    try:
        return oracle.eliminar_pelicula(id_pelicula)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ****************** Routers para sección ADMIN

@router.get("/empleados", response_model=List[EmpleadoList], tags=["Administracion"])
def listar_empleados():
    try:
        return oracle.get_all_empleados()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
@router.get("/clientes", response_model=List[ClienteList], tags=["Administracion"])
def listar_clientes():
    try:
        return oracle.get_all_clientes()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/facturas", response_model=List[Factura], tags=["Administracion"])
def listar_facturas():
    try:
        return oracle.get_all_facturas()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    

@router.post("/crear_empleado", tags=["Administracion"])
def crear_empleado(data: EmpleadoInput):
    try:
        return oracle.crear_empleado(data.dict())
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
@router.post("/actualizar_empleado", tags=["Administracion"])
def actualizar_empleado(data: EmpleadoInput):
    try:
        resultado= oracle.actualizar_empleado(data.dict())
        print("resultadoooo", resultado)
        if resultado:
            return resultado
        raise HTTPException(status_code=404, detail="Empleado no encontrado")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/eliminar_empleado", tags=["Administracion"])
def eliminar_empleado(id_persona: int):
    try:
        return oracle.eliminar_empleado(id_persona)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
@router.post("/get_cajero", tags=["Empleado"])
def get_cajero(data: ConsultaDocumento):
    try:
        result = oracle.get_cajero(documento=data.documento)
        if result:
            return result
        raise HTTPException(status_code=404, detail="Cajero no encontrado")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
    
@router.get("/cargos", response_model=List[Cargo], tags=["Administracion"])
def listar_cargos():
    try:
        return oracle.get_cargos()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/consultar_empleado_documento", tags=["Administracion"])
def consultar_empleado_documento(data: ConsultaDocumento):
    try:
        result = oracle.consultar_empleado_por_documento(documento=data.documento)
        if result:
            return result
        raise HTTPException(status_code=404, detail="Empleado no encontrado")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/tipo_clientes", response_model=List[TipoClientes], tags=["Administracion"])
def listar_tipo_clientes():
    try:
        return oracle.get_tipo_clientes()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ****************** Routers para sección VENTAS

@router.post("/comprar_boleto", tags=["Ventas"])
def comprar_boleto(data: BoletoCompra):
    try:
        return oracle.comprar_boleto(
            cliente_id=data.cliente_id,
            funcion_id=data.funcion_id,
            asiento_id=data.asiento_id,
            tipo_boleto=data.tipo_boleto,
            metodo_pago= data.metodo_pago,
            empleado_id=data.empleado_id
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/comprar_snack", tags=["Ventas"])
def comprar_snack(data: SnackCompra):
    try:
        return oracle.comprar_snack(
            cliente_id=data.cliente_id,
            snack_id=data.snack_id,
            cantidad=data.cantidad,
            id_empleado=data.empleado_id,
            metodo_pago=data.metodo_pago
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/ventas", response_model=List[Venta], tags=["Ventas"])
def listar_ventas():
    try:
        return oracle.get_all_ventas()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    

@router.get("/promociones", response_model=List[PromocionOut], tags=["Ventas"])
def listar_promociones():
    try:
        return oracle.get_promociones()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
@router.post("/detalle_factura", response_model=FacturaDetalle, tags=["Ventas"])
def detalle_factura(data: FacturaID):
    try:
        result = oracle.get_factura_detalle(data.id_factura)
        if result:
            return result
        raise HTTPException(status_code=404, detail="Factura no encontrada")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    

@router.get("/detalle_promocion", response_model=PromocionDetalle, tags=["Ventas"])
def detalle_promocion(id_promocion: int):
    try:
        result = oracle.get_promocion_detalle(id_promocion)
        if result:
            return result
        raise HTTPException(status_code=404, detail="Promoción no encontrada")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    
# ****************** Routers para sección COFITERIA

@router.get("/snacks", response_model=List[Snack], tags=["Cofiteria"])
def listar_snacks():
    try:
        snacks = oracle.get_all_snacks()
        return snacks
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/snacks_bajo_stock", tags=["Cofiteria"])
def snacks_bajo_stock():
    try:
        return oracle.obtener_snacks_bajo_stock()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/snacks_top", tags=["Cofiteria"])
def snacks_top():
    try:
        return oracle.get_snacks_mas_vendidos()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/agregar_snack", response_model=SnackResponse, tags=["Cofiteria"])
def nuevo_snack(data: SnackInput):
    try:
        return oracle.insertar_snack(
            nombre=data.nombre,
            categoria=data.categoria,
            precio=data.precio,
            stock=data.stock,
            stock_minimo=data.stock_minimo
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
# ****************** Routers para sección CLIENTE

@router.post("/registrar_cliente", tags=["Cliente"])
def registrar_cliente(data: ClienteInput):
    try:
        return oracle.registrar_cliente(data.dict())
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/clientes_top", tags=["Cliente"])
def clientes_top():
    try:
        return oracle.get_clientes_top()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/consultar_cliente_documento", tags=["Cliente"])
def consultar_cliente_documento(data: ConsultaDocumento):
    try:
        result = oracle.get_info_cliente_por_documento(documento=data.documento)
        if result:
            return result
        raise HTTPException(status_code=404, detail="Cliente no encontrado")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/actualizar_cliente", tags=["Cliente"])
def actualizar_cliente(data: ClienteActualizar):
    try:
        resultado= oracle.actualizar_datos_cliente(data.dict())
        print("resultadoooo", resultado)
        if resultado:
            return resultado
        raise HTTPException(status_code=404, detail="Cliente no encontrado")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
# ****************** Routers para sección INFO SALA

@router.post("/asientos_disponibles", tags=["Info Sala"])
def asientos_disponibles(info: FuncionID):
    try:
        return oracle.consultar_asientos_disponibles(info.funcion_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/salas", response_model=List[Sala],tags=["Info Sala"])
def listar_salas():
    try:
        return oracle.get_all_salas()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/salas_inactivas",tags=["Info Sala"])
def salas_inactivas():
    try:
        return oracle.get_salas_inactivas()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
# ****************** Routers para sección FUNCION

@router.post("/funciones_por_pelicula", tags=["Funcion"])
def funciones_por_pelicula(info: PeliculaID):
    try:
        return oracle.funciones_por_pelicula(info.pelicula_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/funciones_por_fecha", tags=["Funcion"])
def funciones_filtradas(
    fecha: Optional[str] = Query(default=None, description="Formato YYYY-MM-DD"),
):
    try:
        return oracle.get_funciones_filtradas(fecha=fecha)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/eliminar_funcion", tags=["Funcion"])
def eliminar_funcion(id_funcion: int):
    try:
        return oracle.eliminar_funcion(id_funcion)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
