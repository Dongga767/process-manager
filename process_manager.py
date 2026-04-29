import psutil

#получение списка процессов
def get_processes():

    processes = []

    for proc in psutil.process_iter(
        ['pid', 'name', 'cpu_percent', 'memory_percent', 'exe']):
        try:

            info = proc.info

            processes.append({
                "pid": info['pid'],
                "name": info['name'],
                "cpu": info['cpu_percent'],
                "memory": round(info['memory_percent'], 2),
                "path": info['exe']
            })

        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return processes
    
    


def kill_process(pid):

    try:

        process = psutil.Process(pid)

        process.terminate()

        return True

    except psutil.NoSuchProcess:
        return False

    except psutil.AccessDenied:
        return False
