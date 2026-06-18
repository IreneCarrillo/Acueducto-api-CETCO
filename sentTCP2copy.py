import socket
import time
import sys
import threading
import logging

# Configuración del servidor
# HOST = '6.tcp.ngrok.io'  # dirección IP local
HOST = '127.0.0.1'  # dirección IP local
# PORT = 12045  # puerto para escuchar
PORT = 6000  # puerto para escuchar

# Función para enviar una trama
def enviar_trama(trama):
    try:   
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:                    
                s.connect((HOST, PORT))
                s.sendall(trama[0].encode())
                time.sleep(1)
                s.sendall(trama[1].encode())
                time.sleep(1)
                s.sendall(trama[2].encode())
                time.sleep(1)
                s.sendall(trama[3].encode())
                time.sleep(1)
                s.sendall(trama[4].encode())
                s.close()
    except socket.error:        
        logging.debug('Error al enviar la trama {}'.format(trama))
        logging.debug('Cerrando el programa...')
        logging.debug('Error: {}'.format(sys.exc_info()[0]))
            

# Lista de tramas a enviar
tramas = [
    '$10000003CK8400/01/01 07:3300:ZONE:8$',
    '$10000003DO2100/01/01 07:33011$',
    '$10000003TM1100/01/01 07:3300026$',
    '$10000003DI2000/01/01 07:340200$',
    '$10000003AD2200/01/01 07:340230.0000,012.0357$'
]

# Cantidad de veces que se enviarán las tramas en paralelo
num_veces = 1

# Crear un hilo para cada envío en paralelo
threads = []
for i in range(num_veces):
    # for trama in tramas:
    t = threading.Thread(target=enviar_trama, args=(tramas,))
    threads.append(t)
    t.start()

# Esperar a que todos los hilos terminen
for t in threads:
    t.join()

logging.debug('Todas las tramas han sido enviadas')
