import psycopg2

dsn = "host=localhost port=5432 dbname=sno_db user=sno password=sno_pass sslmode=require"

conn = psycopg2.connect(dsn)
c = conn.cursor()
