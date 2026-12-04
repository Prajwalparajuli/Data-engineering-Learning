### 1. What Is Hadoop

- Hadoop is a framework that keeps and processes very large data.
- It uses a **cluster**. 
	- A cluster is a group of many computers (**nodes**) that operate together.
- One computer cannot keep or process petabytes of data. Hadoop divides the data and the work between many nodes.

Hadoop has 3 main parts:

```mermaid
flowchart TB
    U[You / Your Pipeline] --> P
    subgraph Hadoop
        P["MapReduce<br/>(Processing: does the work)"]
        Y["YARN<br/>(Resources: gives CPU and memory)"]
        H["HDFS<br/>(Storage: keeps the data)"]
        P --> Y --> H
    end
```

| Part      | Function                     | Simple comparison                    |
| --------- | ---------------------------- | ------------------------------------ |
| HDFS      | Keeps the data               | The hard disk of the cluster         |
| YARN      | Gives CPU and memory to jobs | The operating system of the cluster  |
| MapReduce | Processes the data           | The program that runs on the cluster |
**Note:** The main idea of Hadoop: **move the code to the data, not the data to the code.** Code is small (KB). Data is large (TB).
Here is section 2 with the write path, block size, block vs input split, checksums, replication commands, fsck, the balancer and trash added:
### 2. HDFS: How Data Is Kept

- HDFS divides each file into **blocks**. The default block size is **128 MB**.
- HDFS keeps each block on a different node.
- HDFS keeps **3 copies** of each block. This is **replication**.

Example: a 300 MB file.

```mermaid
flowchart LR
    F["sales.csv<br/>300 MB"] --> B1["Block 1<br/>128 MB"]
    F --> B2["Block 2<br/>128 MB"]
    F --> B3["Block 3<br/>44 MB"]

    B1 --> N1[Node 1]
    B1 --> N2[Node 2]
    B1 --> N4[Node 4]
    B2 --> N2
    B2 --> N3[Node 3]
    B2 --> N5[Node 5]
    B3 --> N1
    B3 --> N3
    B3 --> N5
```

**Note:** The last block uses only 44 MB of disk, not 128 MB.

**Note:** 1 TB of data uses **3 TB** of disk, because of the 3 copies.

```bash
hdfs dfs -put sales.csv /data/raw/        # Copy a local file to HDFS
hdfs dfs -ls /data/raw/                   # List the files
hdfs dfs -du -h /data/raw/                # Show the size
hdfs dfs -get /data/raw/sales.csv .       # Copy a file from HDFS to local
```

#### 2.1 HDFS Design Goals

HDFS is designed for specific conditions:

|HDFS is good for|HDFS is bad for|
|---|---|
|Very large files (GB to TB)|Many small files|
|Large sequential reads|Fast random reads|
|Write once, read many|Frequent updates to a file|
|Cheap hardware that can fail|Low-latency queries (milliseconds)|

**Note:** "Write once, read many" means that you can add data to the end of a file. You cannot change data in the middle of a file.

**CAUTION:** HDFS is not a database. Do not use it for frequent updates to rows.

#### 2.2 Why the Block Size Is Large

- A normal file system uses blocks of approximately 4 KB.
- HDFS uses blocks of 128 MB.

|Reason|Explanation|
|---|---|
|Less disk seek time|The disk reads one long piece, not many small pieces.|
|Less NameNode memory|1 TB in 128 MB blocks is approximately 8,000 blocks. 1 TB in 4 KB blocks is approximately 268 million blocks.|
|Good task size|Usually, one map task reads one block.|

**Note:** You can set the block size for each file with `dfs.blocksize`. Some teams use 256 MB for very large files.

#### 2.3 Block vs Input Split

| Block                | Input Split                    |                             |
| -------------------- | ------------------------------ | --------------------------- |
| Type                 | Physical                       | Logical                     |
| Made by              | HDFS                           | MapReduce / Spark           |
| Purpose              | Keeps the data on disk         | Gives data to one task      |
| Knows about records? | No. It cuts at exactly 128 MB. | Yes. It keeps full records. |

```text
Block 1                        | Block 2
... row 998 | row 999 | row 10 | 00 (rest) | row 1001 ...
                         └── one record crosses the block boundary

Split 1 reads to the end of row 1000 (it reads a small part of Block 2).
Split 2 starts at row 1001.
```

**Note:** Usually, 1 split = 1 block = 1 map task.

#### 2.4 How a Client Writes a File

```mermaid
sequenceDiagram
    participant C as Client
    participant NN as NameNode
    participant D1 as DataNode 1
    participant D2 as DataNode 2
    participant D3 as DataNode 3
    C->>NN: 1. Create /data/raw/sales.csv
    NN-->>C: 2. OK. Write Block 1 to DN1, DN2, DN3
    C->>D1: 3. Send data in packets
    D1->>D2: 4. Forward packets
    D2->>D3: 5. Forward packets
    D3-->>D2: 6. Acknowledge
    D2-->>D1: Acknowledge
    D1-->>C: Acknowledge
    C->>NN: 7. Block 1 is complete. Next block?
```

- The client sends data to the first DataNode only.
- Each DataNode forwards the data to the next DataNode. This is the **replication pipeline**.
- The acknowledgements go back in the opposite direction.

**Note:** The data does not go through the NameNode. The NameNode only gives the DataNode list.

**Note:** If a DataNode fails during a write, HDFS removes it from the pipeline and continues with the other DataNodes. Later, the NameNode makes the missing copy.

#### 2.5 Data Integrity (Checksums)

Disks can become corrupt. HDFS uses **checksums** to find bad data.

- When a client writes data, HDFS calculates a checksum (CRC) for each 512 bytes.
- When a client reads data, it calculates the checksum again and compares the two values.
- Each DataNode also has a **block scanner**. It examines the blocks on a schedule.

```mermaid
flowchart LR
    R[Client reads Block 1 from DN1] --> C{Checksum OK?}
    C -->|Yes| OK[Use the data]
    C -->|No| B[Report the bad copy to NameNode]
    B --> O[Read Block 1 from DN2]
    B --> F[NameNode deletes the bad copy and makes a new good copy]
```

**Note:** One bad copy does not cause data loss, because 2 good copies remain.

#### 2.6 Replication Management

|Status|Meaning|What HDFS does|
|---|---|---|
|**Under-replicated**|A block has fewer copies than the target|Makes new copies|
|**Over-replicated**|A block has more copies than the target|Deletes the extra copies|
|**Missing / Corrupt**|No good copy of the block remains|Cannot repair. Data is lost.|

```bash
hdfs dfs -setrep -w 2 /data/archive/          # Change the replication to 2
hdfs fsck /data/raw/ -files -blocks -locations # Show the blocks and their nodes
hdfs fsck / | grep -i "corrupt\|missing"       # Find corrupt or missing blocks
```

**Note:** You can set a different replication factor for each file. Use less replication for data that you can make again. Use more replication for important data that many jobs read.

**CAUTION:** Replication factor 1 means no copies. If that node fails, the data is lost.

#### 2.7 Balancer

- When you add new nodes, they are empty. The old nodes stay full.
- The **balancer** moves blocks from full nodes to empty nodes.

```bash
hdfs balancer -threshold 10   # Each node must be within 10% of the cluster average
```

**CAUTION:** The balancer uses network bandwidth. Run it when the cluster is not busy.

#### 2.8 Trash

- When you delete a file, HDFS moves it to the `.Trash` folder of the user. You can recover it there for a fixed time.
- This is true only if the administrator sets `fs.trash.interval` to more than 0.

```bash
hdfs dfs -rm /data/raw/sales.csv              # Moves the file to trash
hdfs dfs -rm -skipTrash /data/raw/sales.csv   # Deletes the file permanently
```

**CAUTION:** Do not use `-skipTrash` in pipelines unless you are sure. You cannot recover the data.

**Summary of section 2:**

```text
Block           = 128 MB physical piece of a file
Input split     = logical piece for one task (keeps full records)
Replication     = 3 copies on different nodes
Write pipeline  = Client → DN1 → DN2 → DN3, acknowledgements come back
Checksum        = finds corrupt data; HDFS reads another copy
fsck            = examines the health of files and blocks
Balancer        = moves blocks to new nodes
Trash           = deleted files stay there for a fixed time
```
### 3. NameNode and DataNode

HDFS has a master and workers.

|Node|Role|What it keeps|
|---|---|---|
|**NameNode** (master)|Knows where all data is|Metadata: file names, directories, permissions, and the list of blocks for each file|
|**DataNode** (worker)|Keeps the real data|The blocks, on its disks|

**How a client reads a file:**

```mermaid
sequenceDiagram
    participant C as Client
    participant NN as NameNode
    participant DN as DataNodes
    C->>NN: Where are the blocks of sales.csv?
    NN-->>C: Block 1 is on Node 1, 2, 4. Block 2 is on Node 2, 3, 5...
    C->>DN: Read Block 1 from Node 1
    C->>DN: Read Block 2 from Node 2
    DN-->>C: Data
```

**Note:** The data does not go through the NameNode. The client reads the data directly from the DataNodes.

#### 3.1 How the NameNode Keeps Metadata

The NameNode keeps all metadata **in memory**, so lookups are fast. It also keeps metadata on disk in 2 files:

|File|What it is|Simple comparison|
|---|---|---|
|**FsImage**|A full snapshot of the file system metadata at one point in time|A saved game|
|**EditLog**|A log of each change after the last FsImage (create, delete, rename)|The list of moves after the save|

```text
FsImage (Monday 00:00)  +  EditLog (all changes since Monday 00:00)  =  Current metadata
```

**Note:** The NameNode does not write the full FsImage for each change. That is too slow. It adds each change to the EditLog, because adding to a log is fast.

**Note:** The FsImage does **not** keep block locations. The NameNode learns the block locations from the DataNodes (see 3.3).

#### 3.2 Checkpoint

- The EditLog becomes larger each time a change occurs.
- A large EditLog makes the NameNode start very slowly, because the NameNode must apply all changes again.
- A **checkpoint** merges the EditLog into a new FsImage. Then a new, empty EditLog starts.

```mermaid
flowchart LR
    A[Old FsImage] --> M{Merge}
    B[EditLog] --> M
    M --> C[New FsImage]
    M --> D[New empty EditLog]
```

**Note:** The **Secondary NameNode** (in a cluster without HA) or the **Standby NameNode** (in an HA cluster) does the checkpoint. The active NameNode does not do this work.

**CAUTION:** The Secondary NameNode is not a backup and cannot replace the NameNode. Its only job is to do checkpoints.

#### 3.3 Heartbeats and Block Reports

|Message|From → To|Frequency (default)|Purpose|
|---|---|---|---|
|**Heartbeat**|DataNode → NameNode|Every 3 seconds|"I am alive."|
|**Block report**|DataNode → NameNode|At start-up, then every 6 hours|"These are all the blocks that I have."|

**Note:** If the heartbeats from a DataNode stop for approximately 10 minutes, the NameNode marks that node as dead. Then it makes new copies of that node's blocks on other nodes.

**Note:** The NameNode builds the block location map from the block reports.

#### 3.4 NameNode Start-up and Safe Mode

```mermaid
flowchart TB
    S1[1. Load the FsImage into memory] --> S2[2. Apply the EditLog]
    S2 --> S3[3. Enter safe mode]
    S3 --> S4[4. Receive block reports from DataNodes]
    S4 --> S5{Are enough blocks reported?}
    S5 -->|No| S4
    S5 -->|Yes| S6[5. Leave safe mode. Normal operation.]
```

- **Safe mode** is a read-only state. You can read files. You cannot write or delete files.
- The NameNode leaves safe mode when enough blocks are reported (default: 99.9% of blocks).

```bash
hdfs dfsadmin -safemode get     # Show the safe mode status
hdfs dfsadmin -safemode leave   # Leave safe mode manually
```

**CAUTION:** If a pipeline fails with "Name node is in safe mode", the NameNode is starting or has a problem. Do not leave safe mode manually until you know why the blocks are missing.

#### 3.5 NameNode High Availability (HA)

Without HA, the NameNode is a **single point of failure**. If it stops, the full cluster stops.

```mermaid
flowchart TB
    subgraph ZooKeeper
        ZK[ZooKeeper<br/>selects the active NameNode]
    end
    A[Active NameNode] -->|writes EditLog| J
    subgraph J[JournalNodes - usually 3]
        J1[JN 1]
        J2[JN 2]
        J3[JN 3]
    end
    J -->|reads EditLog| S[Standby NameNode]
    ZK -.-> A
    ZK -.-> S
    DN[DataNodes] -->|heartbeats and block reports| A
    DN -->|heartbeats and block reports| S
```

|Component|Role|
|---|---|
|**Active NameNode**|Does all client operations|
|**Standby NameNode**|Keeps the same metadata as the active NameNode. Does checkpoints. Is ready to replace the active NameNode.|
|**JournalNodes**|Keep the shared EditLog. A write is valid when most JournalNodes (2 of 3) accept it.|
|**ZooKeeper + ZKFC**|Monitor the NameNodes. If the active NameNode fails, they make the standby NameNode active (**automatic failover**).|

**Note:** The DataNodes send reports to the two NameNodes. Then the standby NameNode always knows the block locations.

**CAUTION:** Only one NameNode can be active at a time. If two NameNodes are active, the metadata becomes corrupt (**split-brain**). The JournalNodes prevent this. They accept writes from only one NameNode.

**Summary of section 3:**

```text
NameNode memory  = full metadata (fast)
FsImage          = snapshot on disk
EditLog          = changes after the snapshot
Checkpoint       = FsImage + EditLog → new FsImage
Block reports    = how the NameNode learns block locations
Safe mode        = read-only state during start-up
HA               = Active + Standby + JournalNodes + ZooKeeper
```
### 4. Small Files Problem

**What is a small file?** A small file is a file that is much smaller than the HDFS block size (128 MB).

- Each file uses NameNode memory, even a very small file.
- Each small file also makes one map task. Many tasks start and stop. This is slow.

```text
Same data (1 TB), different number of files:

8,000 files × 128 MB      →  NameNode: OK      Map tasks: 8,000
10,000,000 files × 100 KB →  NameNode: full    Map tasks: 10,000,000
```

#### 4.1 Why Small Files Occur

|Cause|Example|
|---|---|
|Streaming jobs|Kafka → HDFS writes one file every minute|
|Too many partitions|`PARTITIONED BY (dt, hour, country)` makes thousands of folders|
|Too many reducers or Spark tasks|2,000 tasks each write one file, even for 1 GB of data|
|Frequent small loads|An hourly job adds a 5 MB file each run|
|Source systems|The source sends many small CSV or JSON files|

#### 4.2 Effects of Small Files

```mermaid
flowchart TB
    SF[Many small files] --> A[NameNode memory becomes full]
    SF --> B[Too many tasks: start-up time is larger than the work]
    SF --> C[File listing is slow]
    SF --> D[Many disk seeks: reads are slow]
    SF --> E[Compression is less effective]
    A --> X[Cluster becomes slow or unstable]
    B --> X
    C --> X
    D --> X
```

**Note:** Each file and each block uses approximately 150 bytes of NameNode memory. 10 million small files use approximately 3 GB of NameNode memory.

#### 4.3 How to Find Small Files

```bash
hdfs dfs -count /data/events/            # Shows: directories, files, total size
hdfs fsck /data/events/ | grep "Average block size"
```

```text
Example output of -count:
DIR_COUNT   FILE_COUNT   SIZE
   720        2,500,000   300 GB    → average file size = 120 KB. This is a problem.
```

**Note:** Average file size = total size ÷ number of files. If the average is much less than 128 MB, you have a small files problem.

#### 4.4 How to Fix Small Files

|Solution|How it works|
|---|---|
|**Compaction job**|A scheduled job reads many small files and writes a few large files.|
|**Fewer output files**|In Spark, use `coalesce()` or `repartition()` before the write.|
|**Hive merge settings**|Hive merges small output files at the end of a job.|
|**Fewer partitions**|Partition by `dt` only, not by `dt` and `hour` and `country`.|
|**Container formats**|Put many small files into one SequenceFile, Avro file, or HAR (Hadoop Archive).|
|**Combine input**|`CombineFileInputFormat` gives many small files to one map task.|
|**Table formats**|Iceberg, Delta Lake, and Hudi have built-in compaction (`OPTIMIZE`, `rewrite_data_files`).|

```python
# Spark: compact one partition into larger files
df = spark.read.parquet("/data/events/dt=2026-12-01/")
df.repartition(4).write.mode("overwrite").parquet("/data/events_compacted/dt=2026-12-01/")
```

```sql
-- Hive: merge small output files
SET hive.merge.mapfiles=true;
SET hive.merge.mapredfiles=true;
SET hive.merge.smallfiles.avgsize=134217728;   -- 128 MB
```

**Note:** Target file size: **128 MB to 1 GB**.

**CAUTION:** Do not use `repartition(1)` on large data. One task then writes all the data, and this is very slow.

**CAUTION:** Small files are also a problem on Amazon S3. S3 has no NameNode, but listing and opening many files is slow and costs money.

**Summary of section 4:**

```text
Small file   = much smaller than 128 MB
Causes       = streaming, too many partitions, too many tasks
Effects      = NameNode memory, too many tasks, slow listing
Find         = hdfs dfs -count, average file size
Fix          = compaction, coalesce/repartition, fewer partitions, table formats
```
### 5. Replication and Rack Awareness

- A **rack** is a group of nodes on one network switch.
- Nodes in the same rack communicate fast. Communication between racks is slower.
- A full rack can fail, for example when its switch or power supply fails.

```mermaid
flowchart TB
    CS[Core Switch]
    CS --- S1[Rack Switch 1]
    CS --- S2[Rack Switch 2]
    subgraph Rack 1
        S1 --- N1[Node 1]
        S1 --- N2[Node 2]
        S1 --- N3[Node 3]
    end
    subgraph Rack 2
        S2 --- N4[Node 4]
        S2 --- N5[Node 5]
        S2 --- N6[Node 6]
    end
```

#### 5.1 What Is Rack Awareness

- **Rack awareness** means that the NameNode knows which node is in which rack.
- The administrator gives this information with a topology script (`net.topology.script.file.name`).

```bash
hdfs dfsadmin -printTopology     # Shows the racks and their nodes
```

**CAUTION:** If rack awareness is not set, HDFS puts all nodes in `/default-rack`. Then all 3 copies can be in the same rack. If that rack fails, the data is lost.

#### 5.2 Block Placement Policy (Replication Factor 3)

|Copy|Location|Reason|
|---|---|---|
|Copy 1|The node of the writer. If the writer is not a DataNode, a random node.|Fast write|
|Copy 2|A node on a **different rack**|Safe if Rack 1 fails|
|Copy 3|A **different node on the same rack as Copy 2**|Only one transfer between racks|

```mermaid
flowchart LR
    subgraph Rack 1
        A[Node 1<br/>Copy 1]
        B[Node 2]
    end
    subgraph Rack 2
        C[Node 4<br/>Copy 2]
        D[Node 5<br/>Copy 3]
    end
    A -->|across racks: 1 time| C -->|same rack: fast| D
```

**Note:** This policy is a balance:

- **Safety:** the data is on 2 racks. One rack can fail.
- **Speed:** the data crosses between racks only one time.

**Note:** If the replication factor is more than 3, HDFS puts the extra copies on random nodes. Usually, each rack has a maximum of 2 copies of one block.

#### 5.3 Which Copy a Client Reads

The client reads from the **nearest** copy:

```text
1st choice → Copy on the same node     (no network)
2nd choice → Copy on the same rack     (one switch)
3rd choice → Copy on a different rack  (core switch)
```

#### 5.4 When a Node or Rack Fails

```mermaid
flowchart TB
    F[Node 4 fails] --> H[Heartbeats stop for approximately 10 minutes]
    H --> D[NameNode marks Node 4 as dead]
    D --> U[Blocks on Node 4 are now under-replicated]
    U --> P[NameNode sorts the blocks by priority]
    P --> R[DataNodes copy the blocks to other nodes]
    R --> OK[Each block has 3 copies again]
```

**Note:** Blocks with only 1 copy left have the highest priority. HDFS copies them first.

#### 5.5 Erasure Coding (Hadoop 3)

- Replication keeps 3 full copies. This uses 3× disk space.
- **Erasure coding (EC)** divides the data into pieces and calculates **parity** pieces. Parity is extra data that can rebuild lost pieces.

```text
Replication (3×):     [D1][D1][D1]  [D2][D2][D2] ...      → 200% extra space

Erasure coding RS-6-3:  [D1][D2][D3][D4][D5][D6] + [P1][P2][P3]
                        6 data pieces            + 3 parity pieces
                        Any 3 pieces can be lost. → 50% extra space
```

|                              | Replication (3×)                   | Erasure Coding (RS-6-3)           |
| ---------------------------- | ---------------------------------- | --------------------------------- |
| Disk space                   | 3×                                 | 1.5×                              |
| Failures that it can survive | 2 nodes                            | 3 nodes                           |
| Read speed                   | Fast                               | Slower                            |
| CPU use                      | Low                                | Higher (it must calculate parity) |
| Data locality                | Yes                                | No (the data is on many nodes)    |
| Best for                     | Hot data that jobs read frequently | Cold data and archives            |

```bash
hdfs ec -listPolicies
hdfs ec -setPolicy -path /data/archive -policy RS-6-3-1024k
```

**CAUTION:** Do not use erasure coding for hot data or for many small files. The repair of a lost piece is slow, and EC needs enough nodes (at least 9 for RS-6-3).

**Summary of section 5:**

```text
Rack               = group of nodes on one switch
Rack awareness     = NameNode knows the rack of each node
Placement (RF=3)   = Copy 1 local, Copy 2 + 3 on one different rack
Read               = from the nearest copy
Node failure       = NameNode makes new copies (lowest copy count first)
Erasure coding     = 1.5× space, for cold data
```
### 6. YARN: How Resources Are Given

YARN manages the CPU and memory of the cluster.

#### 6.1 Why YARN (Yet Another Resources Negotiator) Was Made

In Hadoop 1, one component (the **JobTracker**) did all the work:

```mermaid
flowchart LR
    subgraph "Hadoop 1"
        JT["JobTracker<br/>- manages resources<br/>- schedules all tasks<br/>- monitors all jobs"]
        JT --> T1[TaskTracker]
        JT --> T2[TaskTracker]
    end
    subgraph "Hadoop 2+ (YARN)"
        RM["ResourceManager<br/>- manages resources only"]
        AM1["ApplicationMaster (Job A)<br/>- manages Job A"]
        AM2["ApplicationMaster (Job B)<br/>- manages Job B"]
        RM --> AM1
        RM --> AM2
    end
```

|Problem in Hadoop 1|Solution in YARN|
|---|---|
|The JobTracker was a bottleneck. The limit was approximately 4,000 nodes.|Each job has its own ApplicationMaster.|
|Only MapReduce could run.|Any engine can run: Spark, Hive (Tez), Flink.|
|Fixed "map slots" and "reduce slots" wasted resources.|Flexible containers of CPU and memory.|

#### 6.2 YARN Components

|Component|Where it runs|Role|
|---|---|---|
|**ResourceManager (RM)**|Master node|Gives resources to all jobs|
|↳ **Scheduler**|Inside the RM|Decides which job gets which resources|
|↳ **ApplicationsManager**|Inside the RM|Accepts jobs and starts their ApplicationMasters|
|**NodeManager (NM)**|Each worker node|Starts and monitors containers. Reports to the RM.|
|**ApplicationMaster (AM)**|One for each job|Asks for containers and controls the tasks of its job|
|**Container**|Worker node|A set of CPU and memory where one task runs|

#### 6.3 How a Job Runs

```mermaid
sequenceDiagram
    participant C as Client
    participant RM as ResourceManager
    participant NM as NodeManagers
    participant AM as ApplicationMaster
    C->>RM: 1. Submit the job
    RM->>NM: 2. Start an ApplicationMaster
    NM->>AM: (AM starts in a container)
    AM->>RM: 3. I need 10 containers
    RM-->>AM: 4. Use these nodes
    AM->>NM: 5. Start the tasks in containers
    NM-->>AM: 6. Task status
    AM-->>C: 7. Job is complete
    AM->>RM: 8. Release all containers
```

**Note:** The AM asks for containers on the nodes that have the data. This gives **data locality**.

#### 6.4 Schedulers

The Scheduler decides the order of jobs and their share of resources.

|Scheduler|How it works|Use|
|---|---|---|
|**FIFO**|First job in, first job served. Other jobs wait.|Test clusters only|
|**Capacity**|Each queue gets a fixed percentage of the cluster. A queue can use free resources of other queues.|Default in Apache Hadoop. Usual in companies with many teams.|
|**Fair**|All running jobs get an equal share over time.|Mixed small and large jobs|

```text
Capacity Scheduler example:

root (100%)
 ├── etl        60%   → nightly pipelines
 ├── analytics  30%   → ad-hoc queries
 └── default    10%   → other jobs
```

```bash
spark-submit --queue etl my_job.py     # Send a Spark job to the "etl" queue
```

**CAUTION:** If your job stays in the ACCEPTED state for a long time, the queue has no free resources. Examine the queue in the ResourceManager web UI (port 8088).

#### 6.5 Container Memory Settings

|Setting|Meaning|
|---|---|
|`yarn.nodemanager.resource.memory-mb`|Total memory that YARN can use on one node|
|`yarn.nodemanager.resource.cpu-vcores`|Total CPU cores that YARN can use on one node|
|`yarn.scheduler.minimum-allocation-mb`|Smallest container|
|`yarn.scheduler.maximum-allocation-mb`|Largest container|

```text
Example node: 64 GB RAM, 16 cores

Operating system and services  →  8 GB
YARN (memory-mb)               → 56 GB
Containers of 8 GB each        →  7 containers on this node
```

**Note:** For Spark on YARN, the container size = executor memory + **memory overhead** (default: 10% of executor memory, minimum 384 MB).

```text
spark.executor.memory = 8 GB
memory overhead       = 0.8 GB
YARN container        = 8.8 GB (YARN rounds it up)
```

**CAUTION:** If you see "Container killed by YARN for exceeding memory limits":

1. Increase `spark.executor.memoryOverhead`.
2. Or increase `spark.executor.memory`.
3. Or give less data to each task (more partitions).

#### 6.6 Spark on YARN: Client Mode vs Cluster Mode

|                             | Client mode                          | Cluster mode                                     |
| --------------------------- | ------------------------------------ | ------------------------------------------------ |
| Where the driver runs       | On your machine (the client)         | In a container on the cluster                    |
| Use                         | Interactive work, notebooks, testing | Production pipelines (for example, from Airflow) |
| If your machine disconnects | The job fails                        | The job continues                                |

```bash
spark-submit --master yarn --deploy-mode cluster my_job.py
```

#### 6.7 YARN Commands

```bash
yarn application -list                         # Show running jobs
yarn application -status <application_id>     # Show the status of one job
yarn application -kill <application_id>       # Stop a job
yarn logs -applicationId <application_id>     # Show the logs of a finished job
yarn node -list                                # Show the NodeManagers
```

**Note:** `yarn logs` works only if **log aggregation** is on. Log aggregation collects the logs from all nodes into HDFS after the job finishes.

#### 6.8 ResourceManager High Availability

- Without HA, the ResourceManager is a single point of failure.
- With HA, there is an **active** RM and a **standby** RM. ZooKeeper selects the active RM.
- If the active RM fails, the standby RM becomes active. Running jobs can continue.

**Note:** This is the same idea as NameNode HA (section 3.5).

**Summary of section 6:**

```text
YARN               = resource manager of the cluster (Hadoop 2+)
ResourceManager    = gives resources (Scheduler + ApplicationsManager)
NodeManager        = runs containers on each node
ApplicationMaster  = one for each job, controls its tasks
Container          = CPU + memory for one task
Schedulers         = FIFO, Capacity (default), Fair
Spark on YARN      = container = executor memory + overhead
Cluster mode       = use for production
```
### 7. MapReduce: How Data Is Processed

**What is MapReduce?** MapReduce is a programming model. It processes large data in parallel on many nodes.

MapReduce has 3 main steps:

1. **Map**: Read the input. Make key-value pairs.
2. **Shuffle and Sort**: Send all pairs with the same key to the same reducer. Sort them by key.
3. **Reduce**: Combine the values for each key.

**Example: count the words.**

```mermaid
flowchart LR
    subgraph Input
        I1["'data is big'"]
        I2["'big data'"]
    end
    subgraph Map
        M1["data,1<br/>is,1<br/>big,1"]
        M2["big,1<br/>data,1"]
    end
    subgraph "Shuffle & Sort"
        S1["big → [1,1]"]
        S2["data → [1,1]"]
        S3["is → [1]"]
    end
    subgraph Reduce
        R1["big, 2"]
        R2["data, 2"]
        R3["is, 1"]
    end
    I1 --> M1
    I2 --> M2
    M1 --> S1 & S2 & S3
    M2 --> S1 & S2
    S1 --> R1
    S2 --> R2
    S3 --> R3
```

**Note:** In SQL terms:

|MapReduce|SQL|
|---|---|
|Map|`SELECT`, `WHERE`|
|Shuffle|`GROUP BY` (puts same keys together)|
|Reduce|`SUM()`, `COUNT()`|

#### 7.1 The Full Data Flow

The 3 main steps have smaller steps inside them:

```mermaid
flowchart TB
    subgraph "Map side (one map task)"
        A[HDFS block] --> B[InputFormat<br/>makes InputSplits]
        B --> C[RecordReader<br/>reads one record at a time]
        C --> D[Mapper<br/>makes key-value pairs]
        D --> E[Memory buffer<br/>default 100 MB]
        E --> F[Partition + Sort + Combiner]
        F --> G[Spill files on local disk]
        G --> H[Merge spills<br/>into one sorted file]
    end
    subgraph "Reduce side (one reduce task)"
        I[Fetch<br/>copy its partition from each mapper] --> J[Merge sort]
        J --> K[Reducer<br/>combines values for each key]
        K --> L[OutputFormat + RecordWriter]
        L --> M[HDFS output file<br/>part-r-00000]
    end
    H -->|Shuffle over network| I
```

|Step|What it does|
|---|---|
|**InputFormat**|Divides the input into InputSplits. Example: `TextInputFormat`.|
|**RecordReader**|Reads one record from the split. For text, one record = one line. Key = byte position, value = line.|
|**Mapper**|Your code. It makes zero, one, or many key-value pairs for each record.|
|**Memory buffer**|Keeps the map output in memory. At 80% full, it writes to disk (a **spill**).|
|**Partition**|Decides which reducer gets each key (section 8).|
|**Sort**|Sorts the pairs by key inside each partition.|
|**Combiner**|Optional. A small reduce on the map side (section 8).|
|**Merge spills**|Merges all spill files into one sorted file for each map task.|
|**Fetch (Shuffle)**|Each reducer copies its partition from all mappers over HTTP.|
|**Merge sort**|The reducer merges the sorted pieces into one sorted input.|
|**Reducer**|Your code. It gets one key and all its values.|
|**OutputFormat**|Writes the result to HDFS. Example: `TextOutputFormat`.|

**Note:** The map output goes to the **local disk**, not to HDFS. It is temporary data. Only the final reduce output goes to HDFS.

#### 7.2 Code Example

**Hadoop Streaming (Python):** You can write the mapper and reducer in any language. They read from `stdin` and write to `stdout`.

```python
# mapper.py
import sys
for line in sys.stdin:
    for word in line.split():
        print(f"{word}\t1")
```

```python
# reducer.py  (the input is already sorted by key)
import sys
current, count = None, 0
for line in sys.stdin:
    word, n = line.rstrip("\n").split("\t")
    if word != current:
        if current:
            print(f"{current}\t{count}")
        current, count = word, 0
    count += int(n)
if current:
    print(f"{current}\t{count}")
```

```bash
hadoop jar hadoop-streaming.jar \
  -input /data/raw/text/ \
  -output /data/out/wordcount/ \
  -mapper mapper.py -reducer reducer.py \
  -file mapper.py -file reducer.py
```

**Java (structure only):**

```java
// Mapper<InputKey, InputValue, OutputKey, OutputValue>
public class WordMapper extends Mapper<LongWritable, Text, Text, IntWritable> {
    public void map(LongWritable key, Text value, Context ctx) { ... ctx.write(word, one); }
}

// Reducer<InputKey, InputValue, OutputKey, OutputValue>
public class SumReducer extends Reducer<Text, IntWritable, Text, IntWritable> {
    public void reduce(Text key, Iterable<IntWritable> values, Context ctx) { ... ctx.write(key, sum); }
}
```

**Note:** Hadoop uses its own types (`Text`, `IntWritable`, `LongWritable`). These types are fast to send across the network (**serialization**).

#### 7.3 Number of Mappers and Reducers

|              | How the number is set                                                    |
| ------------ | ------------------------------------------------------------------------ |
| **Mappers**  | Hadoop sets it. 1 mapper for each InputSplit (usually 1 for each block). |
| **Reducers** | You set it with `mapreduce.job.reduces`. The default is 1.               |

```text
Input: 10 GB in 128 MB blocks  → approximately 80 mappers
Reducers: you choose           → each reducer writes one output file
```

**Note:** Each reducer writes one file: `part-r-00000`, `part-r-00001`, and so on. 200 reducers make 200 files.

**Note:** A **map-only job** has 0 reducers. Use it for work that needs no grouping, for example filters or format changes. There is no shuffle, so it is much faster.

**CAUTION:** With only 1 reducer, one task does all the reduce work. With too many reducers, you make the small files problem (section 4).

**Common keys map to common reducer**

#### 7.4 Output Commit and the `_SUCCESS` File

- Each task first writes to a **temporary folder**.
- When the task finishes correctly, Hadoop moves its file to the final folder. This is the **commit**.
- When the full job finishes correctly, Hadoop writes an empty `_SUCCESS` file.

```text
/data/out/wordcount/
   ├── _SUCCESS
   ├── part-r-00000
   └── part-r-00001
```

**Note:** In pipelines, check for the `_SUCCESS` file before the next job reads the data. Airflow sensors often do this.

**CAUTION:** If the output folder already exists, the job fails. Hadoop does this to prevent loss of data. Delete the folder first, or write to a new folder.

#### 7.5 Counters

**Counters** count events during a job. Hadoop shows them at the end of the job.

|Counter type|Examples|
|---|---|
|Built-in|Map input records, Reduce output records, Bytes read, Spilled records|
|Custom|Bad records, Null values, Records skipped|

```python
# Hadoop Streaming: increase a custom counter (write to stderr)
import sys
sys.stderr.write("reporter:counter:DataQuality,BadRecords,1\n")
```

**Note:** Use custom counters for **data quality checks**. For example, count the rows that fail validation.

#### 7.6 Common MapReduce Patterns

|Pattern|Map|Reduce|
|---|---|---|
|**Filter**|Keep only rows that match a condition|None (map-only)|
|**Aggregate**|Key = group column, value = number|Sum, count, average|
|**Distinct**|Key = value, value = null|Write each key one time|
|**Top-N**|Keep the local top N|Select the global top N|
|**Inverted index**|Key = word, value = document ID|List of document IDs for each word|

#### 7.7 Joins in MapReduce

**Reduce-side join:** Use this when the two tables are large.

```mermaid
flowchart LR
    A["orders<br/>(cust_id, amount)"] --> M1["Map: key = cust_id<br/>value = 'O', amount"]
    B["customers<br/>(cust_id, name)"] --> M2["Map: key = cust_id<br/>value = 'C', name"]
    M1 --> S[Shuffle by cust_id]
    M2 --> S
    S --> R["Reduce: for each cust_id,<br/>join 'C' rows with 'O' rows"]
```

**Map-side join (broadcast join):** Use this when one table is small.

```mermaid
flowchart LR
    SM["Small table: customers"] -->|Distributed Cache:<br/>copy to each node| M
    BG["Large table: orders"] --> M["Map: look up the customer<br/>in memory and join"]
    M --> O[Output: no shuffle, no reduce]
```

**Note:** A map-side join has no shuffle, so it is much faster. Spark uses the same idea in its **broadcast join**.

**CAUTION:** The small table must fit in the memory of each map task.

#### 7.8 Limits of MapReduce

|Limit|Result|
|---|---|
|Writes to disk after each step|Slow|
|One job = one map + one reduce|Complex logic needs many jobs in a chain|
|No reuse of data in memory|Bad for iterative work (machine learning, graphs)|
|High start-up time|Bad for interactive queries|
|Low-level code|Much code for simple logic|

```text
MapReduce:  Job 1 → HDFS → Job 2 → HDFS → Job 3 → HDFS   (disk at each step)
Spark:      Step 1 → memory → Step 2 → memory → Step 3   (disk only at the end)
```

**Note:** Spark replaced MapReduce for most work. But Spark still uses the same ideas: map, shuffle, partition, and reduce. A Spark **stage** ends at each shuffle, the same as a MapReduce job.

**CAUTION:** The shuffle is the most expensive step in MapReduce and in Spark. It moves data across the network and writes to disk. Decrease the shuffle when you can (filter early, use a combiner, use a broadcast join).

**Summary of section 7:**

```text
Map              = record → key-value pairs
Shuffle & Sort   = same key goes to the same reducer, sorted
Reduce           = combine the values for each key
Map output       = local disk (temporary), final output = HDFS
Mappers          = 1 for each split; Reducers = you set them
Map-only job     = 0 reducers, no shuffle
_SUCCESS         = the job finished correctly
Counters         = count events, use for data quality
Joins            = reduce-side (large + large), map-side (large + small)
Limits           = disk at each step, so Spark replaced it
```
### 8. Combiner and Partitioner

- **Combiner**: a small reducer that runs after the map step, on the same node. It makes the data smaller before the shuffle.
- **Partitioner**: decides which reducer gets each key. The default is `hash(key) % number_of_reducers`.

```text
Without combiner:  Node 1 sends ("data",1) 500 times  → 500 records on network
With combiner:     Node 1 sends ("data",500) 1 time   → 1 record on network
```

**CAUTION:** **Data skew** occurs when one key has much more data than the other keys. One reducer does most of the work, and the full job waits for it.

```text
Reducer 1: ██                  (key = "US-small")
Reducer 2: ███                 (key = "UK")
Reducer 3: ██████████████████  (key = "US")  ← the job waits here
```

To fix data skew, add a random prefix to the hot key (**salting**). For example, change `US` to `US_1`, `US_2`, `US_3`.
### 9. Data Locality

YARN tries to run each task near its data.

```text
Best   →  Task on the same node as the block     (no network)
Good   →  Task on the same rack                  (one switch)
Worst  →  Task on a different rack               (across racks)
```

**Note:** This is the "move code to data" idea in practice.
### 10. Fault Tolerance

- If a task fails, YARN starts it again on a different node.
- If a task is much slower than the others, Hadoop starts a copy on a different node. It uses the result of the copy that finishes first. This is **speculative execution**.

**Note:** Tasks must be **idempotent**. If a task runs two times, the result must be the same.

**CAUTION:** Do not write to an external system (for example, a database) from inside a task. A retry can write the same data two times.
### 11. File Formats

|Format|Layout|Use|
|---|---|---|
|Text / CSV|Row|Raw input only|
|Avro|Row|Ingestion and streaming. Supports schema changes.|
|Parquet|Column|Analytics. Usual with Spark.|
|ORC|Column|Analytics. Usual with Hive.|

**Row vs column layout:**

```text
Row (CSV, Avro):         Column (Parquet, ORC):
1, Austin, 50            id:     1, 2, 3
2, Dallas, 30            city:   Austin, Dallas, Austin
3, Austin, 20            amount: 50, 30, 20

SUM(amount) reads all    SUM(amount) reads only the amount column
```

**Note:** Column formats read only the columns that a query needs. They also compress well, often 5× to 10× smaller than CSV.

**CAUTION:** Use a splittable format. A large `.gz` text file is not splittable, so only one task can read it.
### 12. Hive: SQL on Hadoop

- Hive lets you query HDFS data with SQL.
- Hive keeps the table definitions in the **Hive Metastore**.
- A **partition** is a folder for one value of a column, for example a date.

```text
/data/sales/
   ├── dt=2026-11-29/part-0001.parquet
   ├── dt=2026-11-30/part-0001.parquet
   └── dt=2026-12-01/part-0001.parquet
```

```sql
CREATE EXTERNAL TABLE sales (id INT, city STRING, amount DOUBLE)
PARTITIONED BY (dt STRING)
STORED AS PARQUET
LOCATION '/data/sales/';

SELECT SUM(amount) FROM sales WHERE dt = '2026-12-01';  -- Reads one folder only
```

**Note:** **Partition pruning** means Hive reads only the folders that the query needs.

**Note:** Many tools use the Hive Metastore today: Spark, Trino, and AWS Glue Data Catalog.

**CAUTION:** Do not partition by a column that has very many values, for example `user_id`. This makes the small files problem.
### 13. Hadoop Ecosystem

```mermaid
flowchart TB
    subgraph "Workflow"
        O[Oozie / Airflow]
    end
    subgraph "Query and Processing"
        HV[Hive<br/>SQL]
        SP[Spark<br/>in-memory]
        MR[MapReduce<br/>batch]
        HB[HBase<br/>NoSQL]
    end
    subgraph "Resources"
        Y[YARN]
    end
    subgraph "Storage"
        H[HDFS]
    end
    Z[ZooKeeper<br/>coordination]
    O --> HV & SP & MR
    HV & SP & MR --> Y --> H
    HB --> H
    Z -.-> H & HB
```

|Tool|Function|
|---|---|
|Hive|SQL on HDFS|
|Spark|Fast processing in memory. Runs on YARN.|
|HBase|NoSQL database for fast random reads and writes|
|Sqoop|Moves data between HDFS and relational databases (retired)|
|Oozie|Schedules workflows. Today, teams usually use Airflow.|
|ZooKeeper|Coordinates nodes. Used for NameNode High Availability.|

**Note:** For interviews, know the function of each tool. You do not need deep knowledge of all of them.
### 14. Hadoop Today

|Then (Hadoop)|Now (Modern stack)|
|---|---|
|HDFS|Amazon S3, ADLS, GCS|
|MapReduce|Spark|
|On-premises cluster|Amazon EMR, Dataproc, Databricks|
|Oozie|Airflow|
|Hive Metastore|Hive Metastore, AWS Glue Data Catalog, Unity Catalog|

- Spark replaced MapReduce for most work. Spark keeps data in memory between steps, so it is often 10× to 100× faster.
- Cloud object storage replaced HDFS in many companies. You do not manage disks or replication.

**Note:** The Hadoop ideas are still important. Spark and cloud data lakes use the same ideas: blocks, partitions, data locality, shuffle, and data skew. If you understand Hadoop, you understand why Spark operates as it does.

**CAUTION:** S3 is not a file system. Rename and list operations on many files are slow. Design your pipelines for this.