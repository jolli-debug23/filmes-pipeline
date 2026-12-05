import duckdb
con = duckdb.connect()
for t in ["fato_filme","dim_data","dim_genero","dim_origem","dim_perfil","ponte_filme_genero","fato_oscar_genero_decada"]:
    print("\n==", t)
    print(con.sql(f"DESCRIBE SELECT * FROM 'data/gold/{t}.parquet'").df()[["column_name","column_type"]])