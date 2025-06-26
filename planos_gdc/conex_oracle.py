import oracledb
from decouple import config

try:
    oracledb.init_oracle_client(lib_dir=config("ORACLE_CLIENT_PATH"))
except oracledb.ProgrammingError as e:
    if "DPY-2017" not in str(e):
        raise

dsn = f"(DESCRIPTION=(ADDRESS=(PROTOCOL=TCP)(HOST={config('HOST')})(PORT={config('PORT')}))(CONNECT_DATA=(SID={config('SID')})))"

def conectar_oracle():
    return oracledb.connect(user=config("USER"), password=config("PASS"), dsn=dsn)
