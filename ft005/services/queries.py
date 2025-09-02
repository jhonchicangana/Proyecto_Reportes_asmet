
# Supongamos que vienen del formulario:
#fecha_inicio = request.POST.get("fecha_inicio")  # '2025/08/01'
#fecha_fin = request.POST.get("fecha_fin")        # '2025/08/31'


query_costos_1 = """DROP TABLE TMP_BRR_FT005_ALL_OCT23"""

query_costos2 = """  
         CREATE  TABLE TMP_BRR_FT005_ALL_OCT23  AS 
         SELECT
            sum(dmc_vadb)- sum(dmc_vacr) VALOR_CAUSADO,
             substr(CUE_CODI, 1, 8) as concepto_contable,
             TER_CODA as NUMERO_IDENTIFICACION
            FROM NF_DMCON a
            INNER JOIN GN_TERCE B ON B.TER_CODI=A.TER_CODI
            INNER JOIN NF_MCONT C ON C.MCO_CONT=A.MCO_CONT
            WHERE 1=1
            AND MCO_FECH  BETWEEN tO_DATE('{fecha_inicio}', 'YYYY/MM/DD') AND to_date('{fecha_fin}', 'YYYY/MM/DD')            
            AND (CUE_CODI LIKE '5%' OR CUE_CODI LIKE '6%')
            AND MCO_ESTA = 'A'
            GROUP BY 
            TER_CODA,
            substr(CUE_CODI, 1, 8)
"""

query_pagos_ini_drop = """DROP TABLE TMP_BRR_FT005_ANIO"""

query_pagos_ini_create = """ CREATE TABLE TMP_BRR_FT005_ANIO AS 
    select fac_cont from RT_po_vsefah_2025 where  fac_fech between tO_DATE('{fecha_inicio}', 'YYYY/MM/DD') AND to_date('{fecha_fin}', 'YYYY/MM/DD')
    and  top_codi in ( 
    3090, 3089, 3088, 2258, 3086, 3074,
    3072, 3070,3087, 2298, 2268, 3071, 3080, 3081, 3076, 3079, 3085, 2297, 3073, 3082, 3075,
    2216,  2219,   2122,   2129,   2117,   2228,   2115,   2102,   2116,   2103,   2121,   2101, 3084, 3097,2227,2229
    ) """ 
    
query_pagos_ini_delete_dup = """delete
from TMP_BRR_FT005_ANIO
where 
rowid not in
(select min(rowid)
from TMP_BRR_FT005_ANIO
group by fac_cont
)""" 

query_soporte21_drop = """DROP TABLE TMP_BRR_FT005_DOC_SOPORTE_21"""

query_create_soporte21 = """     CREATE TABLE TMP_BRR_FT005_DOC_SOPORTE_21 AS 
      select  fac_tipo,  pr.pvd_coda, f.fac_cont, f.top_codi, f.fac_nume, f.fac_anop, f.fac_mesp, 
       '--------------------' cuenta_db, '--------------------' cuenta_cr, 
       0 as valor_pago, 1900 as ano_pago , -1 as mes_pago,   0 saldo_anticipo_cierre, 0 as top_codi_vsefa ,
       0 top_codi_tesoreria ,
       '--------------------' as cue_codi_tesoreria ,
       '--------------------' as cuenta_db_def_res,
       '--------------------' as cuenta_db_def
       from po_factu f 
       inner join po_cxpag p on p.fac_cont = f.fac_cont
       inner join po_pvdor pr on pr.pvd_codi = p.pvd_codi
       where f.fac_cont in ( select fac_cont from TMP_BRR_FT005_ANIO  )  
       and p.fac_cont in ( select fac_cont from TMP_BRR_FT005_ANIO )
"""

query_index_soporte21 = """ CREATE INDEX I4_TMP_BRR_FT005_DOC_SOPORTE ON TMP_BRR_FT005_DOC_SOPORTE_21 (FAC_CONT) """
query_index_soporte21_2 = """ CREATE INDEX I5_TMP_BRR_FT005_DOC_SOPORTE ON TMP_BRR_FT005_DOC_SOPORTE_21 (pvd_coda, cuenta_db) """
       
query_psoporte21_delete_dup = """delete
from TMP_BRR_FT005_DOC_SOPORTE_21
 where 
 rowid not in
 (select min(rowid)
 from TMP_BRR_FT005_DOC_SOPORTE_21
 group by fac_cont
)"""        

query_pagos_anio_drop =  """ drop table tmp_brr_ft005_pagos_ano"""

query_create_pagos_anio = """create table tmp_brr_ft005_pagos_ano AS ( 
 select a.fac_cont, a.top_codi,  sum(a.fac_vran) valor_pago 
   from RT_po_vsefah_2025 A
   inner join   TMP_BRR_FT005_DOC_SOPORTE_21 b on a.fac_cont = b.fac_cont 
   where A.Top_Codi in (   
     3090, 3089, 3088, 2258, 3086, 3074,
     3072, 3070,3087, 2298, 2268, 3071, 3080, 3081, 3076, 3079, 3085, 2297, 3073, 3082, 3075,
     3082, 3075,    2216,  2219,   2122,   2129,   2117,   2228,   2115,   2102,   2116,   2103,   2121,   2101, 2227,2229,
     3084, 3097
    
   ) 
   and   fac_fech between TO_DATE('{fecha_inicio}', 'YYYY/MM/DD') AND to_date('{fecha_fin}', 'YYYY/MM/DD')
   group by a.fac_cont, a.top_codi)"""
   
query_sp = [
    "SP_FT005_DOC_SOP_21_UP1_VL_PAG",
    "SP_FT005_DOC_SOP_21_UP2_cue_db",
    "SP_FT005_DOC_SOP_21_UP3_CUE_DB",
    "SP_FT005_DOC_SOP_21_UP4_CUE_21",
    "SP_FT005_DOC_SOP_21_UP5_CUE_23",
    "SP_FT005_DOC_SOP_21_UP6_CUE_25",
]   
   

query_drop_ft_005 = """ drop table tmp_tabla_ft005 """

  
query_tabla_ft005 =  """
    create table tmp_tabla_ft005 as select * from tmp_brr_ft005_caus_pagos_ABR21 where 1=0
    """
query_index_ft005 = """
  CREATE INDEX tmp_tabla_ft005_i1 ON tmp_tabla_ft005 (NUMERO_IDENTIFICACION, CONCEPTO_CONTABLE)
  """  

query_insert_causado = """insert into tmp_tabla_ft005( numero_identificacion, concepto_contable, valor_causado)
 (
    select numero_identificacion, concepto_contable, sum(valor_causado) from TMP_BRR_FT005_ALL_OCT23 A
    group by numero_identificacion, concepto_contable 
)"""

   
query_drop_PAGOS_MARZO25 =  """ drop table TMP_BRR_ft005_PAGOS_MARZO25 """   
   
query_pagos_marzo =  """CREATE TABLE TMP_BRR_ft005_PAGOS_MARZO25  as 
SELECT PVD_CODA,SUBSTR(CUENTA_DB, 1,8) AS CUENTA_DB
, SUM(VALOR_PAGO) valor_pago  
FROM TMP_BRR_FT005_DOC_SOPORTE_21
GROUP BY PVD_CODA,SUBSTR(CUENTA_DB, 1,8)"""
   
   
query_index_pagos_marzo = """
  CREATE INDEX TMP_BRR_ft005_PAGOS_i1 ON TMP_BRR_ft005_PAGOS_MARZO25 (pvd_coda, cuenta_db)
  """
  
   
query_update_valor_pag =  [
"SP_FT005_PAGO_FINAL_UP6_PAG",
] 


#""" update tmp_tabla_ft005 a set valor_pagado = (select valor_pago from TMP_BRR_ft005_PAGOS_MARZO25 b
#where a.numero_identificacion = b.pvd_coda and TRIM(a.concepto_contable) = TRIM(SUBSTR(b.cuenta_db,1,8)))"""
   
   
query_insert_pagos_marzo =   """ insert into tmp_tabla_ft005 (numero_identificacion, concepto_contable,valor_pagado ) 
select pvd_coda, substr(cuenta_db,1,8), valor_pago from TMP_BRR_ft005_PAGOS_MARZO25 a 
where 
not exists ( 
    select * from tmp_tabla_ft005 b where b.numero_identificacion = a.pvd_coda 
    and TRIM(B.concepto_contable) = TRIM(SUBSTR(A.cuenta_db,1,8))  
)  """


query_merge_1 =   """MERGE INTO tmp_tabla_ft005 F
USING (
    SELECT TER_CODA, TRIM(TIP_ABRE) AS TIP_ABRE
    FROM GN_TERCE TERC
    INNER JOIN GN_TIPDO TDOC ON TDOC.TIP_CODI = TERC.TIP_CODI
) TERC_JOIN
ON (TO_CHAR(F.NUMERO_IDENTIFICACION) = TERC_JOIN.TER_CODA)
WHEN MATCHED THEN
    UPDATE SET F.TIPO_IDENTIFICACION = TERC_JOIN.TIP_ABRE
    WHERE F.TIPO_IDENTIFICACION IS NULL"""


query_merge_2 =   """MERGE INTO tmp_tabla_ft005 F
USING (
    SELECT TER_CODA, TER_DIVE
    FROM GN_TERCE
) TERC
ON (F.NUMERO_IDENTIFICACION = TERC.TER_CODA)
WHEN MATCHED THEN
    UPDATE SET F.DIGITO_VERIFICACION = TERC.TER_DIVE
    WHERE F.DIGITO_VERIFICACION IS NULL"""


query_merge_3 =   """MERGE INTO tmp_tabla_ft005 F
USING (
    SELECT TER_CODA, TER_NOCO
    FROM GN_TERCE
) TERC
ON (F.NUMERO_IDENTIFICACION = TERC.TER_CODA)
WHEN MATCHED THEN
    UPDATE SET F.RAZON_SOCIAL = TERC.TER_NOCO
    WHERE F.RAZON_SOCIAL IS NULL"""



query_upd_linea =   """ update tmp_tabla_ft005 set linea_negocio=1 """


query_upd_descripcion =   """UPDATE tmp_tabla_ft005 A set descripcion = 0 where trim(concepto_contable) IN (SELECT CONCEPTO_CONTABLE 
FROM TMP_CONCEPTOS_CONTABLES_FT005 A WHERE ( A.concepto_contable LIKE '53010101%' OR A.concepto_contable
LIKE '53010102%' OR A.concepto_contable LIKE '53010302%' OR A.concepto_contable LIKE '54019001%' OR A.concepto_contable
LIKE '54019002%' OR A.concepto_contable LIKE '55021302%'))"""


query_upd_descripcion_3 =   """UPDATE tmp_tabla_ft005 A set descripcion = 3 where  trim(concepto_contable) IN (SELECT CONCEPTO_CONTABLE FROM TMP_CONCEPTOS_CONTABLES_FT005 b 
WHERE  b.CONCEPTO_CONTABLE like '21050702%')"""


query_upd_descripcion_7 =   """UPDATE tmp_tabla_ft005 A set descripcion = 7 where trim(concepto_contable) IN (SELECT  CONCEPTO_CONTABLE FROM TMP_CONCEPTOS_CONTABLES_FT005 A 
WHERE (A.CONCEPTO_CONTABLE LIKE '23010202%'))"""
  


query_upd_descripcion_8 =   """UPDATE tmp_tabla_ft005 A set descripcion = 8 where trim(concepto_contable) IN (SELECT CONCEPTO_CONTABLE FROM TMP_CONCEPTOS_CONTABLES_FT005 A
WHERE (A.concepto_contable LIKE '51050402%' OR A.concepto_contable LIKE '51361402%' OR A.concepto_contable LIKE '51030101%' OR A.concepto_contable LIKE '51131302%'  
OR A.concepto_contable LIKE '51020502%'    OR A.concepto_contable LIKE  '51150302%'    OR A.concepto_contable LIKE '51020602%' OR A.concepto_contable LIKE '51200302%'   
OR A.concepto_contable LIKE '51060502%'    OR A.concepto_contable LIKE '51010101%'    OR A.concepto_contable LIKE '51050301%' OR A.concepto_contable LIKE '51140102%'   
OR A.concepto_contable LIKE '51050101%'    OR A.concepto_contable LIKE '51360602%'    OR A.concepto_contable LIKE '23010302%' OR A.concepto_contable LIKE '21240102%'   
OR A.concepto_contable LIKE '23020202%'    OR A.concepto_contable LIKE '51010102%'    OR A.concepto_contable LIKE '51170102%' OR A.concepto_contable LIKE '51090202%'   
OR A.concepto_contable LIKE '51150902%'    OR A.concepto_contable LIKE '51130802%'    OR A.concepto_contable LIKE '51130102%' OR A.concepto_contable LIKE '51131202%'  
OR A.concepto_contable LIKE '51070202%'    OR A.concepto_contable LIKE '51070702%'    OR A.concepto_contable LIKE '51010902%' OR A.concepto_contable LIKE '51030401%'  
OR A.concepto_contable LIKE '51360301%'    OR A.concepto_contable LIKE '51130302%'    OR A.concepto_contable LIKE '23011002%' OR A.concepto_contable LIKE '23012001%'  
OR A.concepto_contable LIKE '23010601%'     OR A.concepto_contable LIKE '21330102%'    OR A.concepto_contable LIKE '25090702%' OR A.concepto_contable LIKE '51180102%'  
OR A.concepto_contable LIKE '21050102%'    OR A.concepto_contable LIKE '51050102%'    OR A.concepto_contable LIKE '51060602%' OR A.concepto_contable LIKE '51010602%'    
OR A.concepto_contable LIKE '51030802%'    OR A.concepto_contable LIKE '51060402%'    OR A.concepto_contable LIKE '51020102%'    OR A.concepto_contable LIKE '51090602%'  
OR A.concepto_contable LIKE '51130402%'    OR A.concepto_contable LIKE '51110202%'    OR A.concepto_contable LIKE '51030201%'    OR A.concepto_contable LIKE '51120102%'    
OR A.concepto_contable LIKE '51150602%'    OR A.concepto_contable LIKE '51240102%'   OR A.concepto_contable LIKE '23010401%'    OR A.concepto_contable LIKE '25040202%'   
OR A.concepto_contable LIKE '25090302%'    OR A.concepto_contable LIKE '51180302%'   OR A.concepto_contable LIKE '51360402%'    OR A.concepto_contable LIKE'51040102%'    
OR A.concepto_contable LIKE '51160302%'    OR A.concepto_contable LIKE '51040202%'    OR A.concepto_contable LIKE '51160102%'    OR A.concepto_contable LIKE '51070502%'
OR A.concepto_contable LIKE '51140602%'    OR A.concepto_contable LIKE '23012202%'    OR A.concepto_contable LIKE '23011001%'    OR A.concepto_contable LIKE '23012201%'   
OR A.concepto_contable LIKE '25090802%'    OR A.concepto_contable LIKE '25090101%'    OR A.concepto_contable LIKE '51210102%'    OR A.concepto_contable LIKE '51180402%'  
OR A.concepto_contable LIKE '51050302%'    OR A.concepto_contable LIKE '51020302%'    OR A.concepto_contable LIKE '51170502%'    OR A.concepto_contable LIKE '51360802%'   
OR A.concepto_contable LIKE '51080302%'    OR A.concepto_contable LIKE '51150502%'    OR A.concepto_contable LIKE '51130602%'    OR A.concepto_contable LIKE '51130202%'  
OR A.concepto_contable LIKE '51160402%'    OR A.concepto_contable LIKE '51151202%'    OR A.concepto_contable LIKE '51130702%'    OR A.concepto_contable LIKE '51170302%'   
OR A.concepto_contable LIKE '23010402%'    OR A.concepto_contable LIKE '23012101%'    OR A.concepto_contable LIKE '25090402%'    OR A.concepto_contable LIKE '23020201%'   
OR A.concepto_contable LIKE '51030102%'    OR A.concepto_contable LIKE '51030402%'    OR A.concepto_contable LIKE '51010802%'    OR A.concepto_contable LIKE '51020301%'  
OR A.concepto_contable LIKE '51361102%'    OR A.concepto_contable LIKE '51090802%'    OR A.concepto_contable LIKE '51240202%'    OR A.concepto_contable LIKE '51150202%'  
OR A.concepto_contable LIKE '51090502%'    OR A.concepto_contable LIKE '51070402%'    OR A.concepto_contable LIKE '23010602%'    OR A.concepto_contable LIKE '23010301%'   
OR A.concepto_contable LIKE '25090602%'    OR A.concepto_contable LIKE '25090502%'    OR A.concepto_contable LIKE '25090701%'    OR A.concepto_contable LIKE '51170402%'   
OR A.concepto_contable LIKE '51140202%'    OR A.concepto_contable LIKE '51131002%'    OR A.concepto_contable LIKE '51070602%'    OR A.concepto_contable LIKE '51050501%'  
OR A.concepto_contable LIKE '51070302%'    OR A.concepto_contable LIKE '51050201%'    OR A.concepto_contable LIKE '51110102%'     OR A.concepto_contable LIKE '23010102%'  
OR A.concepto_contable LIKE '25090102%'    OR A.concepto_contable LIKE '25090601%'    OR A.concepto_contable LIKE '51050502%'    OR A.concepto_contable LIKE '51030202%'   
OR A.concepto_contable LIKE '51050202%'    OR A.concepto_contable LIKE '51360502%'    OR A.concepto_contable LIKE '51130902%'    OR A.concepto_contable LIKE '51131102%'    
OR A.concepto_contable LIKE '51060802%'    OR A.concepto_contable LIKE '51060102%'    OR A.concepto_contable LIKE '51070802%'     OR A.concepto_contable LIKE '51050401%'   
OR A.concepto_contable LIKE '23012002%'    OR A.concepto_contable LIKE '23012102%'    OR A.concepto_contable LIKE '25090501%'    OR A.concepto_contable LIKE '25090502%'   
OR A.concepto_contable LIKE '21050501%'    OR A.concepto_contable LIKE '21050502%'    OR A.concepto_contable LIKE '21051102%'    OR A.concepto_contable LIKE '21240101%'   
OR A.concepto_contable LIKE '23010101%'    OR A.concepto_contable LIKE '23010201%'    OR A.concepto_contable LIKE '25010302%'    OR A.concepto_contable LIKE '51040101%'  
OR A.concepto_contable LIKE '51040201%'     OR A.concepto_contable LIKE '51070102%'    OR A.concepto_contable LIKE '51090302%'    OR A.concepto_contable LIKE '51090702%'  
OR A.concepto_contable LIKE '51121602%'    OR A.concepto_contable LIKE '51360102%'   OR A.concepto_contable LIKE '21050101%'))"""


query_upd_descripcion_9 = """ UPDATE tmp_tabla_ft005 A set descripcion = 9 where trim(concepto_contable) IN (SELECT CONCEPTO_CONTABLE FROM TMP_CONCEPTOS_CONTABLES_FT005 A 
WHERE (    A.concepto_contable = '13130101'    OR A.concepto_contable = '13130102'    OR A.concepto_contable = '13130302'    OR A.concepto_contable = '13132601'  
OR A.concepto_contable = '13132602'    OR A.concepto_contable = '13160702'    OR A.concepto_contable = '21050801'    OR A.concepto_contable = '21050802'    
OR A.concepto_contable = '21050901'    OR A.concepto_contable = '21051501'    OR A.concepto_contable = '21051502'    OR A.concepto_contable = '61020101'    
OR A.concepto_contable = '61020102'    OR A.concepto_contable = '61020201'    OR A.concepto_contable = '61020401'    OR A.concepto_contable = '61020402'   
OR A.concepto_contable = '61020501'    OR A.concepto_contable = '61021001'    OR A.concepto_contable = '61021002'    OR A.concepto_contable = '61021101'    
OR A.concepto_contable = '61021301'    OR A.concepto_contable = '61021302'    OR A.concepto_contable = '61021502'    OR A.concepto_contable = '61030102'    
OR A.concepto_contable = '61030502'    OR A.concepto_contable = '61030601'    OR A.concepto_contable = '61030602'    OR A.concepto_contable = '61030702'   
OR A.concepto_contable = '61030801'    OR A.concepto_contable = '61090101'    OR A.concepto_contable = '61090102'   OR A.concepto_contable = '61090401'    
OR A.concepto_contable = '61090501'    OR A.concepto_contable = '61090601'    OR A.concepto_contable = '61090602'    OR A.concepto_contable = '61090701'   
OR A.concepto_contable = '61090702'  OR A.concepto_contable = '61021501'    OR A.concepto_contable = '61021503'    OR A.concepto_contable = '61030802' 
OR A.concepto_contable = '21161401'  OR A.concepto_contable = '61090201' OR A.concepto_contable = '61090202' OR A.concepto_contable LIKE '61030701'
OR A.CONCEPTO_CONTABLE = '61020602'))"""

query_upd_anio = """ update tmp_tabla_ft005
set anio = TO_CHAR(TO_DATE('{fecha_fin}', 'YYYY-MM-DD'), 'YYYY'),
    mes  = TO_CHAR(TO_DATE('{fecha_fin}', 'YYYY-MM-DD'), 'MM') """


query_upd_ft_final = """INSERT INTO HISTORICO_ft005_ALL (
 LINEA_NEGOCIO, TIPO_IDENTIFICACION, NUMERO_IDENTIFICACION, 
 DIGITO_VERIFICACION, RAZON_SOCIAL, CONCEPTO_CONTABLE, 
 DESCRIPCION, VALOR_CAUSADO, VALOR_PAGADO, ANIO, MES
)
SELECT 
 LINEA_NEGOCIO, TIPO_IDENTIFICACION, NUMERO_IDENTIFICACION, 
 DIGITO_VERIFICACION, RAZON_SOCIAL, CONCEPTO_CONTABLE, 
 DESCRIPCION, VALOR_CAUSADO, VALOR_PAGADO, ANIO, MES
FROM tmp_tabla_ft005
"""