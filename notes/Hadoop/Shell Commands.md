```shell

# Switch the user
su username
# Change directory
cd
# Present Working Directory / Looking for current location
pwd
# See how many files and folders are in the present working directory
ls
# Look into more details into the current working directory
ls -l
# List all the files
ls -ll
# List all the files in the target directory
ls data/
# History of all the commands executed
history
# Create a directory
mkdir data
# Go inside a directory
cd data
# Creating hirachical directory
mkdir -p data1/data2/data3
# Going back one directory *into data2 from data 3*
cd ..
# Going back 2 data directory back *into data*
cd ../..
# Crating a file
touch emp.txt
# Simple unix text editor
nano emp.txt
# View the content in this emp.txt
cat emp.txt
# Display columns of metadata in the directory
ll
# Copying file from one directory to another, copy from current directory to data1
cp emp.txt data1
# Deleting the file
rm emp.txt
# Deleting a folder/directory
rm -r data3
# Starting/executing a sh extention file in a directory
sh restartHadoop.sh
# List all the services running in after running the sh file as this file is java oriented file
jps

```

# Hadoop Shell Commands

```hadoop
# List all the files and folders in hadoop root directory
hadoop fs -ls /

# Create data dir on hadoop
hadoop fs -mkdir -p /user/test

# Create recursive directories on hadoop
hadoop fs -makdir -p /user/test/data

# Upload data file (zipcodes.csv) on hdfs
hadoop fs -put zipcodes.csv /user/test/data

# Download file from hdfs to local file system
hadoop fs -get /user/test/data/zipcodes.csv

# Display the data hadoop file content on terminal
hadoop fs -cat /usre/test/data/zipcodes.csv

# List hadoop directory file
hadoop fs -ls /user/test/data

# Remove hadoop single file
hadoop fs -rm /user/test/data/zipcodes.csv

# Remove hadoop dir
hadoop fs -rm -r /user/test/data

8. head and tail

The Hadoop fs shell tail command shows the last 1KB of a file on console or stdout.

hadoop fs -cat /user/test/data/zipcodes.csv \ head -n 1
hadoop fs -cat /user/test/data/zipcodes.csv \ tail -n 1

# For local machine
head -n 1 zipcodes.csv

# du command lets you check the disk usage of a certain file
hadoop fs -du /user/test/data/zipcodes.csv

# Moves files from one location to another.
hadoop fs -mv /user/test/data/zipcodes.csv /data1

Moves the file or directory from the local filesystem to the destination in Hadoop HDFS
hadoop fs -moveFromLocal zipcodes1.csv /data2
```

