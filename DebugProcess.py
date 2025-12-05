import psutil
for proc in psutil.process_iter(['name']):
    try:
        info = proc.info
        if info["name"] == "java.exe":
            print(info["name"])
    except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
        pass

