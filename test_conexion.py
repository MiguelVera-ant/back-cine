import oracledb
import os
from dotenv import load_dotenv

load_dotenv()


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

    cur = conn.cursor()
    cur.execute("SELECT 'CONEXIÓN EXITOSA' FROM dual")
    print(cur.fetchone())
except Exception as e:
    print("maldita conexion", e)


# try:
#     oracledb.init_oracle_client(
#         lib_dir=r"C:\Users\Maria Paula Garzon\Oracle\instantclient_23_8", # HAY QUE DARCARGAR EL INSTANT CLIENT EN DISCO LOCAL C
#         config_dir=r"C:\Users\Maria Paula Garzon\OneDrive - NTT DATA EMEAL\PaugarzonPersonal\Konrad\Wallet_CINE" # LA CARPETA DE WALLET
#     )

#     conn = oracledb.connect(
#         user="ADMIN",
#         password="cineKL2025$$",
#         dsn="cine_medium", # EL ALIAS QUE SALE EN EL TNSNAMES.ORA
#         # wallet_location=r"C:\Users\Maria Paula Garzon\OneDrive - NTT DATA EMEAL\PaugarzonPersonal\Konrad\Wallet_CINE\cwallet.sso" # PUSE DIRECTAMENTE EL CWALLET
#         wallet_location=os.getenv("ORACLE_WALLET_DIR") # PUSE DIRECTAMENTE EL CWALLET
#     )
    
#     print("Conexión exitosa usando el alias correcto")
#     with conn.cursor() as cursor:
#         cursor.execute("SELECT 'Conexión exitosa', SYSDATE FROM dual")
#         print(cursor.fetchone())
    
#     conn.close()

# except Exception as e:
#     print("Error:",e)
