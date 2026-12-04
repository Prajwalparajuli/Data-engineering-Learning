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


```

