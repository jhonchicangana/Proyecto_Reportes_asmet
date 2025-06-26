from procesos.conex_oracle import conectar_oracle

conn = conectar_oracle()

if conn:
    print("✅ Conexión exitosa a Oracle")
    conn.close()
else:
    print("❌ No se pudo conectar a Oracle")
