### 1. What Is Hive

- Hive is a data warehouse tool that operates on top of Hadoop.
- Hive lets you query data in HDFS with SQL. The Hive SQL language is **HiveQL**.
- Hive changes each SQL query into jobs that run on the Hadoop cluster.

**Why Hive was made:**

```text
Without Hive:  Count orders by city  →  Write a Java MapReduce program (approximately 100 lines)
With Hive:     Count orders by city  →  SELECT city, COUNT(*) FROM orders GROUP BY city;
```

**Note:** Hive does not keep data and does not process data itself. It uses Hadoop for the two tasks:

|Task|Hadoop part that does it|
|---|---|
|Keep the data|**HDFS**|
|Give CPU and memory|**YARN**|
|Process the data|**MapReduce**, **Tez**, or **Spark**|
|Keep the table definitions|**Hive Metastore** (part of Hive)|

#### 1.1 Schema-on-Read

| |Schema-on-Write (RDBMS)|Schema-on-Read (Hive)|
|---|---|---|
|When the schema is checked|When you write the data|When you read the data|
|Load speed|Slow (validation at load time)|Fast (Hive only copies or moves files)|
|Bad data|The load fails|The bad value becomes `NULL`|

**Note:** A Hive table is only a **schema on top of files in HDFS**. If you put a file in the table folder, the data is in the table.

**CAUTION:** Hive does not reject bad data. A text value in an `INT` column becomes `NULL` with no error. Do data quality checks on your tables.

### 2. Hive Architecture

```mermaid
flowchart TB
    subgraph Clients
        B[Beeline / JDBC / ODBC<br/>BI tools, Airflow]
    end
    subgraph Hive
        HS2[HiveServer2<br/>accepts queries]
        D["Driver<br/>Compiler → Optimizer → Executor"]
        MS[(Hive Metastore<br/>MySQL / PostgreSQL)]
    end
    subgraph Hadoop
        Y[YARN<br/>runs the jobs]
        E[Tez / MapReduce / Spark<br/>processes the data]
        H[(HDFS<br/>keeps the data files)]
    end
    B --> HS2 --> D
    D <-->|table schema<br/>file locations| MS
    D -->|submit job| Y
    Y --> E
    E <-->|read / write| H
```

|Component|Function|
|---|---|
|**Beeline**|Command-line client. It connects to HiveServer2 with JDBC.|
|**HiveServer2 (HS2)**|Server that accepts queries from many users at the same time. Default port: 10000.|
|**Driver**|Controls the query from start to end.|
|↳ **Compiler**|Parses the SQL. Gets the table schema from the Metastore. Makes a plan.|
|↳ **Optimizer**|Makes the plan more efficient.|
|↳ **Executor**|Sends the jobs to YARN in the correct order.|
|**Metastore**|Keeps the metadata of all databases, tables, and partitions.|

```bash
beeline -u "jdbc:hive2://hive-server:10000/default" -n prajwal
```

**CAUTION:** The old `hive` CLI is deprecated. Use Beeline.
### 3. Hive Metastore

The Metastore keeps the **metadata**. It does not keep the data.

|The Metastore keeps|The Metastore does not keep|
|---|---|
|Database and table names|Rows of data|
|Column names and data types||
|HDFS location of each table and partition||
|File format and SerDe||
|Partition list||
|Table statistics||

```mermaid
flowchart LR
    Q["SELECT * FROM sales<br/>WHERE dt='2026-12-01'"] --> MS[(Metastore)]
    MS -->|"location: hdfs:///data/sales/<br/>format: Parquet<br/>partition dt=2026-12-01 exists"| P[Query plan]
    P --> H[(HDFS: read /data/sales/dt=2026-12-01/)]
```

**Metastore modes:**

|Mode|Database|Use|
|---|---|---|
|Embedded|Derby, inside Hive|Testing only. One user at a time.|
|Local|MySQL / PostgreSQL|Small setups|
|Remote|MySQL / PostgreSQL, with a separate Metastore service (port 9083)|Production. Many tools share it.|

**Note:** The Metastore is the most important part of Hive that is still used today. Many tools read it:

```mermaid
flowchart LR
    MS[(Hive Metastore<br/>or AWS Glue Data Catalog)]
    MS --- S[Spark SQL]
    MS --- T[Trino / Presto]
    MS --- A[Amazon Athena]
    MS --- H[Hive]
    MS --- R[Redshift Spectrum]
```

**Note:** The **AWS Glue Data Catalog** is compatible with the Hive Metastore. On AWS, it often replaces the Metastore.

### 4. How a Query Runs

```mermaid
sequenceDiagram
    participant U as User (Beeline)
    participant HS2 as HiveServer2
    participant D as Driver
    participant MS as Metastore
    participant Y as YARN
    participant H as HDFS
    U->>HS2: 1. SELECT city, SUM(amount) FROM sales GROUP BY city
    HS2->>D: 2. Send the query
    D->>MS: 3. Get schema and HDFS location of "sales"
    MS-->>D: 4. Columns, types, /data/sales/, Parquet
    D->>D: 5. Parse → Logical plan → Optimize → Physical plan (DAG)
    D->>Y: 6. Submit the jobs (Tez / MapReduce)
    Y->>H: 7. Tasks read the files from HDFS
    H-->>Y: Data
    Y-->>D: 8. Results
    D-->>U: 9. Show the results
```

#### 4.1 How SQL Becomes MapReduce

This is the connection between Hive and MapReduce (Hadoop section 7):

```sql
SELECT city, SUM(amount)
FROM sales
WHERE amount > 0
GROUP BY city;
```

```mermaid
flowchart LR
    A["FROM sales<br/>(read HDFS blocks)"] --> B["Map<br/>WHERE amount > 0<br/>emit (city, amount)"]
    B --> C["Shuffle & Sort<br/>GROUP BY city"]
    C --> D["Reduce<br/>SUM(amount)"]
    D --> E["Output<br/>(HDFS temp folder)"]
```

|SQL part|MapReduce step|
|---|---|
|`FROM`|InputFormat reads the HDFS files|
|`SELECT` columns, `WHERE`|Map|
|`GROUP BY`, `JOIN`, `ORDER BY`|Shuffle and Sort|
|`SUM`, `COUNT`, `AVG`|Reduce|

**Note:** A complex query can make many jobs in a chain. Each `GROUP BY` or `JOIN` usually adds a shuffle.

```sql
EXPLAIN SELECT city, SUM(amount) FROM sales GROUP BY city;   -- Shows the plan
```

**Note:** Use `EXPLAIN` to see the stages, the number of shuffles, and the join type.

### 5. Execution Engines

Hive can use 3 engines to run the jobs on YARN:

|Engine|How it works|Status|
|---|---|---|
|**MapReduce**|Each stage is a separate job. Writes to HDFS between jobs.|Deprecated. Slow.|
|**Tez**|Runs all stages as one DAG. Sends data directly between stages.|Default in Hive 2 and later|
|**Spark**|Runs the stages in memory with Spark.|Available. Not used much.|

```text
MapReduce:  Map → Reduce → HDFS → Map → Reduce → HDFS → Map → Reduce
Tez:        Map → Reduce → Reduce → Reduce   (one DAG, no HDFS between stages)
```

```sql
SET hive.execution.engine=tez;
```

**Note:** **LLAP** (Live Long and Process) keeps daemons and a data cache in memory. It gives faster interactive queries on top of Tez.
### 6. Databases and Tables

- A Hive **database** is a folder in HDFS.
- A Hive **table** is a folder inside the database folder.
- The data is the files inside the table folder.

```text
HDFS (default warehouse folder):
/user/hive/warehouse/
   └── retail.db/                    ← database "retail"
         └── orders/                 ← table "orders"
               ├── 000000_0          ← data file
               └── 000001_0          ← data file
```

#### 6.1 Managed Table vs External Table

||Managed (Internal) Table|External Table|
|---|---|---|
|Who controls the data|Hive|You|
|Data location|Hive warehouse folder|Any HDFS or S3 path that you give|
|`DROP TABLE`|Deletes the metadata **and the data**|Deletes the metadata **only**. The files stay.|
|Use|Temporary or intermediate tables|Raw data, shared data, data lake tables|

```sql
-- Managed table
CREATE TABLE orders_tmp (id INT, amount DOUBLE)
STORED AS ORC;

-- External table
CREATE EXTERNAL TABLE orders_raw (id INT, city STRING, amount DOUBLE)
STORED AS PARQUET
LOCATION '/data/raw/orders/';
```

```mermaid
flowchart LR
    subgraph "DROP managed table"
        M1[Metastore entry] -->|deleted| X1[Gone]
        F1[HDFS files] -->|deleted| X2[Gone]
    end
    subgraph "DROP external table"
        M2[Metastore entry] -->|deleted| X3[Gone]
        F2[HDFS files] -->|kept| K[Still in HDFS]
    end
```

**Note:** In data engineering, use **external tables** for raw and shared data. Other tools (Spark, Trino) often read and write the same files.

**CAUTION:** Before you drop a table, run `DESCRIBE FORMATTED table_name`. Find the `Table Type` line. If it shows `MANAGED_TABLE`, the drop deletes the data.

### 7. File Formats and SerDe

- **SerDe** means Serializer/Deserializer.
- A SerDe tells Hive how to read a file into rows and columns, and how to write rows into a file.

```mermaid
flowchart LR
    F[HDFS file bytes] -->|Deserializer| R[Rows and columns]
    R -->|Serializer| F2[HDFS file bytes]
```

|Format|`STORED AS`|Layout|Use|
|---|---|---|---|
|Text / CSV|`TEXTFILE`|Row|Raw input|
|Avro|`AVRO`|Row|Ingestion. Supports schema changes.|
|ORC|`ORC`|Column|Best for Hive. Required for ACID.|
|Parquet|`PARQUET`|Column|Best when Spark and other tools also read the data|

```sql
-- CSV with a header row
CREATE EXTERNAL TABLE customers_csv (id INT, name STRING)
ROW FORMAT DELIMITED FIELDS TERMINATED BY ','
STORED AS TEXTFILE
LOCATION '/data/raw/customers/'
TBLPROPERTIES ("skip.header.line.count"="1");

-- JSON
CREATE EXTERNAL TABLE events_json (id INT, type STRING)
ROW FORMAT SERDE 'org.apache.hive.hcatalog.data.JsonSerDe'
LOCATION '/data/raw/events/';
```

**Note:** Use text formats for the raw layer only. Change the data to ORC or Parquet for the tables that people query.

**CAUTION:** A comma inside a quoted CSV value breaks `FIELDS TERMINATED BY ','`. Use `OpenCSVSerde` for CSV files with quoted values.
### 8. Partitions

- A **partition** is a sub-folder for one value of a column.
- This is the same HDFS folder structure from Hadoop. Hive only gives it a name in the Metastore.

```text
/data/sales/
   ├── dt=2026-11-30/part-0001.parquet
   ├── dt=2026-12-01/part-0001.parquet
   └── dt=2026-12-02/part-0001.parquet
```

```sql
CREATE EXTERNAL TABLE sales (id INT, city STRING, amount DOUBLE)
PARTITIONED BY (dt STRING)
STORED AS PARQUET
LOCATION '/data/sales/';
```

**Note:** The partition column (`dt`) is not inside the data files. Hive gets its value from the folder name.

#### 8.1 Partition Pruning

```mermaid
flowchart LR
    Q["WHERE dt = '2026-12-01'"] --> MS[(Metastore:<br/>list of partitions)]
    MS --> P1["dt=2026-11-30 → skip"]
    MS --> P2["dt=2026-12-01 → READ"]
    MS --> P3["dt=2026-12-02 → skip"]
```

**Note:** Partition pruning reads only the folders that the query needs. For a table with 3 years of daily data, a query for one day reads 1 of 1,095 folders.

**CAUTION:** If you use a function on the partition column, for example `WHERE substr(dt, 1, 7) = '2026-12'`, pruning can fail. Then Hive reads the full table. Use `WHERE dt BETWEEN '2026-12-01' AND '2026-12-31'`.

#### 8.2 Static vs Dynamic Partitions

```sql
-- Static: you give the partition value
INSERT OVERWRITE TABLE sales PARTITION (dt='2026-12-01')
SELECT id, city, amount FROM staging_sales WHERE dt = '2026-12-01';

-- Dynamic: Hive gets the value from the last column of the SELECT
SET hive.exec.dynamic.partition=true;
SET hive.exec.dynamic.partition.mode=nonstrict;

INSERT OVERWRITE TABLE sales PARTITION (dt)
SELECT id, city, amount, dt FROM staging_sales;
```

#### 8.3 New Folders and the Metastore

If a different tool (for example, Spark or an S3 copy) writes a new partition folder, the Metastore does not know about it.

```sql
ALTER TABLE sales ADD PARTITION (dt='2026-12-03');   -- Add one partition
MSCK REPAIR TABLE sales;                               -- Find and add all new folders
SHOW PARTITIONS sales;
```

**CAUTION:** If a query returns no rows for a new date, examine whether the partition is in the Metastore. This is a usual pipeline problem.

**CAUTION:** Do not partition by a column that has very many values, for example `user_id`. This makes millions of folders and the **small files problem** (Hadoop section 4).

### 9. Bucketing

- **Bucketing** divides the data into a fixed number of files with a hash of a column.
- Bucket number = `hash(column) % number_of_buckets`. This is the same as the MapReduce **Partitioner** (Hadoop section 8).

```sql
CREATE TABLE customers_bucketed (id INT, name STRING)
CLUSTERED BY (id) INTO 8 BUCKETS
STORED AS ORC;
```

```text
/user/hive/warehouse/customers_bucketed/
   ├── 000000_0   ← bucket 0: all ids where hash(id) % 8 = 0
   ├── 000001_0   ← bucket 1
   ...
   └── 000007_0   ← bucket 7
```

| |Partition|Bucket|
|---|---|---|
|Physical form|Folder|File|
|Number|Depends on the data (one for each value)|Fixed (you set it)|
|Best column|Few values (date, country)|Many values (customer_id, user_id)|
|Main use|Skip folders (pruning)|Faster joins and sampling|

**Note:** You can use the two together: partition by `dt`, then bucket by `customer_id` inside each partition.

**Note:** If two tables are bucketed by the join key into the same number of buckets, Hive can join bucket 0 with bucket 0, bucket 1 with bucket 1, and so on. This avoids a large shuffle (section 11).

### 10. Loading Data

|Method|What it does|
|---|---|
|`LOAD DATA INPATH`|**Moves** a file from one HDFS folder into the table folder. No processing.|
|`LOAD DATA LOCAL INPATH`|**Copies** a file from the local disk into the table folder.|
|`INSERT INTO`|Runs a query. Adds the result to the table.|
|`INSERT OVERWRITE`|Runs a query. Replaces the table or partition data.|
|`CREATE TABLE AS SELECT` (CTAS)|Makes a new table from a query result.|
|External table `LOCATION`|Point the table to files that already exist. No load.|

```sql
LOAD DATA INPATH '/landing/orders_20261201.csv' INTO TABLE orders_raw;

INSERT OVERWRITE TABLE sales PARTITION (dt='2026-12-01')
SELECT id, city, amount FROM orders_raw WHERE order_date = '2026-12-01';

CREATE TABLE city_totals STORED AS ORC AS
SELECT city, SUM(amount) AS total FROM sales GROUP BY city;
```

**Note:** `INSERT OVERWRITE` on one partition is **idempotent**. If the job runs two times, the result is the same. Use it for daily pipeline loads.

**CAUTION:** `LOAD DATA INPATH` moves the source file. After the load, the file is not in the old folder.

**CAUTION:** `LOAD DATA` does not change the file format. If the table is ORC and the file is CSV, the query fails or returns bad data. Load into a text staging table first. Then use `INSERT ... SELECT` into the ORC table.

### 11. Joins in Hive

Hive uses the same join methods as MapReduce (Hadoop section 7.7):

|Join type|When Hive uses it|Shuffle?|
|---|---|---|
|**Common join** (shuffle join)|Two large tables|Yes|
|**Map join** (broadcast join)|One table is small|No|
|**Bucket map join**|Two tables bucketed on the join key|Small|
|**Sort-merge bucket (SMB) join**|Two tables bucketed and sorted on the join key, same bucket count|No|

```mermaid
flowchart LR
    subgraph "Map join"
        S["Small table: customers"] -->|copy to each task| M["Map tasks<br/>join in memory"]
        L["Large table: orders"] --> M
        M --> O[Result: no reduce step]
    end
```

```sql
SET hive.auto.convert.join=true;      -- Hive changes to a map join when one table is small
SET hive.auto.convert.join.noconditionaltask.size=10000000;   -- Small table limit (bytes)
```

**Note:** Put the filters before the join. Less data goes into the shuffle.

**CAUTION:** **Data skew** in a join makes one reducer slow (Hadoop section 8). Use `SET hive.optimize.skewjoin=true;` or salt the hot keys.
### 12. Query Optimization

|Method|How it helps|Setting or action|
|---|---|---|
|Partition pruning|Reads fewer folders|Filter on the partition column|
|Column formats|Reads only the columns that the query needs|`STORED AS ORC` or `PARQUET`|
|Predicate pushdown|Skips blocks with ORC/Parquet min/max statistics|`hive.optimize.ppd=true`|
|Vectorization|Processes 1,024 rows at a time, not 1 row|`hive.vectorized.execution.enabled=true`|
|Cost-Based Optimizer (CBO)|Selects the best join order and join type|`hive.cbo.enable=true` + statistics|
|Tez engine|One DAG, no HDFS between stages|`hive.execution.engine=tez`|
|Map join|Avoids the shuffle|`hive.auto.convert.join=true`|
|Compression|Less disk and network I/O|`orc.compress=ZLIB` or `SNAPPY`|

```sql
ANALYZE TABLE sales PARTITION (dt='2026-12-01') COMPUTE STATISTICS;
ANALYZE TABLE sales PARTITION (dt='2026-12-01') COMPUTE STATISTICS FOR COLUMNS;
```

**Note:** The CBO needs statistics. Without statistics, it cannot select a good plan.

**CAUTION:** Do not use `SELECT *` on large tables. With column formats, each extra column is extra data to read.

**CAUTION:** `ORDER BY` sends all data to **one reducer**. For large data, use `SORT BY` (sorts inside each reducer) or add a `LIMIT`.
### 13. ACID Transactions

- HDFS files cannot change ("write once, read many"). Then how can Hive do `UPDATE` and `DELETE`?
- Hive writes the changes into new **delta** files. When you read, Hive merges the base files and the delta files.

```text
/warehouse/orders/
   ├── base_0000010/        ← original data
   ├── delta_0000011_0000011/  ← INSERT
   ├── delta_0000012_0000012/  ← UPDATE
   └── delete_delta_0000013_0000013/  ← DELETE
```

```sql
CREATE TABLE orders_acid (id INT, status STRING)
STORED AS ORC
TBLPROPERTIES ('transactional'='true');

UPDATE orders_acid SET status = 'shipped' WHERE id = 101;
DELETE FROM orders_acid WHERE status = 'cancelled';
MERGE INTO orders_acid t USING updates u ON t.id = u.id
WHEN MATCHED THEN UPDATE SET status = u.status
WHEN NOT MATCHED THEN INSERT VALUES (u.id, u.status);
```

**Compaction** merges the delta files:

```mermaid
flowchart LR
    D1[delta 11] --> MI{Minor compaction}
    D2[delta 12] --> MI
    D3[delta 13] --> MI
    MI --> DM[One larger delta]
    B[base] --> MA{Major compaction}
    DM --> MA
    MA --> NB[New base]
```

**Note:** Many delta files make the **small files problem** again. Compaction fixes this. This is the same idea as the HDFS checkpoint (Hadoop section 3.2): base + changes = new base.

**Note:** In Hive 3, managed ORC tables are ACID by default.

**CAUTION:** ACID tables need ORC format. Some other tools cannot read Hive ACID tables correctly.
### 14. Hive vs RDBMS, and Hive Today

| |RDBMS (MySQL, PostgreSQL)|Hive|
|---|---|---|
|Data size|GB to a few TB|TB to PB|
|Query speed|Milliseconds|Seconds to minutes|
|Use|OLTP (many small transactions)|OLAP (large analytical queries)|
|Schema check|On write|On read|
|Updates|Fast row updates|Slow (ACID with delta files)|
|Indexes|Yes|No (uses partitions, buckets, ORC statistics)|

**Hive in the modern data stack:**

|Hive part|Status today|Modern replacement|
|---|---|---|
|HiveQL engine|Still used on old platforms|Spark SQL, Trino, Athena|
|Hive Metastore|**Still very common**|Also AWS Glue Data Catalog, Unity Catalog|
|Hive tables (folders)|Common|Iceberg, Delta Lake, Hudi (table formats)|
|Partitions|Same idea everywhere|Iceberg hidden partitioning|

**Note:** Spark SQL reads Hive tables directly from the Metastore:

```python
spark = SparkSession.builder.enableHiveSupport().getOrCreate()
spark.sql("SELECT city, SUM(amount) FROM sales WHERE dt='2026-12-01' GROUP BY city").show()
```

**Note:** Hive ideas are in all modern tools: the Metastore, external tables, partitions, schema-on-read, and file formats. On AWS, Glue tables and Athena queries use these same ideas.

**CAUTION:** Hive is not for low-latency queries or frequent small updates. For those, use an RDBMS or a NoSQL database.

### Summary: How Hive Connects to Hadoop

```mermaid
flowchart TB
    SQL["HiveQL query"] --> HS2[HiveServer2 + Driver]
    HS2 <--> MS[(Metastore<br/>table = schema + HDFS location)]
    HS2 -->|"SQL → DAG of map/shuffle/reduce"| Y[YARN<br/>containers]
    Y --> T[Tez / MapReduce tasks]
    T <--> H[(HDFS<br/>table = folder<br/>partition = sub-folder<br/>bucket = file)]
```

```text
Hive table        = Metastore schema + HDFS folder
Partition         = HDFS sub-folder (pruning skips folders)
Bucket            = file, made by hash(column) % N (same as the MapReduce Partitioner)
Query             = Driver changes SQL into map / shuffle / reduce stages
Execution         = Tez or MapReduce tasks in YARN containers
Map join          = same as the MapReduce map-side join
ACID              = base + delta files; compaction merges them
Metastore         = still used by Spark, Trino, Athena, and Glue
```

Filter predicate = In where clause there is no partition column
dynamic partitioning = Inserting data from non partitioned table to partitioned table. 