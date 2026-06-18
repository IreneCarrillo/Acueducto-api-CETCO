import socket
import threading
import logging
from datetime import datetime, timedelta

from models.cwtData import cwt_data
from models.cwtDataStore import cwt_data_store
from models.cwtDataStore import cwt_data_model

# Configuración del servidor
#HOST = 'localhost'  # dirección IP local
# dirección IP local para escuchar en todas las interfaces en el contexto del contenedor
HOST = '0.0.0.0'  # dirección IP local
PORT = 6000  # puerto para escuchar
MAX_CONNECTIONS = 100 # número máximo de conexiones entrantes

semaphore = threading.Semaphore(MAX_CONNECTIONS)

activeConnections = 0
lock = threading.Lock()

# Funcion para manejar cada conexión entrante
def handle_connection(conn, addr):        
    with semaphore:    
        global activeConnections
        with lock:
            activeConnections += 1
        
        client_ip, client_port = addr
        date = datetime.now() - timedelta(hours=5)
        formatted_date = date.strftime("%Y-%m-%d %H:%M:%S")
        logging.debug('Conexion establecida desde {} en el puerto {} - {}'.format(client_ip, client_port, formatted_date))
        logging.debug('Mensaje de Debug')
        
        datos_device = cwt_data('','','',[],0,0,'',[],'',[],[],'')
        
        # Manejando las solicitudes del cliente
        while True:
            data = conn.recv(1024)
            if not data:                
                logging.debug('El cliente {} cerró la conexión'.format(addr))

                break                        
            try:                
                data = data.decode()
                
                flag_valid_date = False
                counter_char_date = 0
                flag_valid_hour = False
                counter_char_hour = 0
                # Verificar si data[13:27]  contiene el caracter / de fecha y : de hora
                for i in range(13,27):
                    if data[i] == '/':                        
                        counter_char_date += 1
                    if data[i] == ':':                        
                        counter_char_hour += 1
                if counter_char_date == 2:
                    flag_valid_date = True
                if counter_char_hour == 1:
                    flag_valid_hour = True
                
                if data[0] != '$' or data[-1] != '$' or len(data) > 50 or data[9:13] not in ['CK84','DO21','TM11','DI20','AD22'] or flag_valid_date == False or flag_valid_hour == False:                                        
                    logging.debug('El mensaje no tiene el formato correcto {}'.format(data))
                    #Enviar mensaje de error
                    conn.sendall(b'Error')
                    break
                
                device_id = data[1:9]
                command = data[9:13]
                date_hour = data[13:27]
                channel = data[27:29]
                value = data[29:-1]
                date = datetime.now() - timedelta(hours=5)
                formatted_date = date.strftime("%Y-%m-%d %H:%M:%S")
                logging.debug('Data Recibida AcTuAliZaDo :( {} - {}'.format(data, formatted_date))
                                    
                if command == 'CK84':
                    #Aunque es un string, validar datos_device.device_id que sea un número
                    try:
                        int(device_id)
                        datos_device.device_id = device_id
                        datos_device.info = value
                        if 'ZONE:' in value:
                            datos_device.zona = value.split('ZONE:')[1].strip()    
                    except ValueError:
                        logging.debug('El id del dispositivo no es un número')                                              
                        break                            
                elif command == 'DO21':
                    try:
                        int(device_id)
                        datos_device.device_id = device_id
                        datos_device.info = value    
                    except ValueError:
                        logging.debug('El id del dispositivo no es un número')                                              
                        break
                    datos_device.digital_out_channels = channel
                    datos_device.digital_outputs.append(value)            
                elif command == 'TM11':
                    try:
                        int(value[1:])
                        datos_device.temperature_status = value[0]
                        datos_device.temperature = value[1:]   
                    except ValueError:
                        logging.debug('El valor de temperatura no es un número')                                             
                        break
                elif command == 'DI20':                                            
                        datos_device.digital_in_channels = channel
                        datos_device.digital_inputs.append(value)            
                elif command == 'AD22':
                    try:
                        datos_device.analog_in_channels = channel
                        valores = value.split(',')
                        float(valores[0][0])
                        float(valores[1][0])
                        float(valores[0][1:])
                        float(valores[1][1:])
                        datos_device.analog_status.append(valores[0][0])
                        datos_device.analog_status.append(valores[1][0])
                        datos_device.analog_values.append(valores[0][1:])
                        datos_device.analog_values.append(valores[1][1:])
                        
                        # obtener hora local (sistema) y que quede sin zona horaria es decir UTC
                        date = datetime.now() #+ timedelta(hours=5)            
                        formatted_date = date.strftime("%Y-%m-%dT%H:%M:%S")                            
                        # logging.debug(formatted_date)
                        datos_device.date_hour = formatted_date            
                    except ValueError:
                        logging.debug('Los valores de los canales analógicos no son números')                        
                        break                                        
            
            except Exception as e:                
                logging.debug('Error al procesar el mensaje: {} puede que el mensaje no tenga el formato correcto'.format(e)) 
                break
        
        semaphore.release()
        conn.close()
        with lock:
            activeConnections -= 1
        
        
        if datos_device.device_id == '':
            logging.debug('No se recibieron datos del dispositivo {}'.format(datos_device.device_id))
            return
                
        cwt_data_tcp_server = cwt_data_model()
        cwt_data_tcp_server.device_id = datos_device.device_id
        valor_bateria_float = float(datos_device.analog_values[1])
        valor_bateria_perc = ((valor_bateria_float*100)/13).__round__(2)
        valor_bateria_str = str(valor_bateria_perc)
        cwt_data_tcp_server.bateria = valor_bateria_str
        valor_presion = float(datos_device.analog_values[0])        
        valor_presion_value = valor_presion.__round__(2)
        valor_presion_str = str(valor_presion_value)
        cwt_data_tcp_server.presion = valor_presion_str
        cwt_data_tcp_server.estado = '0'
        cwt_data_tcp_server.nivel = '0'
        cwt_data_tcp_server.fecha_hora = datos_device.date_hour
        cwt_data_tcp_server.zona = datos_device.zona
        cwt_data_store.data_store.append(cwt_data_tcp_server)
    
    
def ejecutarServidor():    
    # Creación del socket del servidor
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR,1) # Para que el puerto se libere al cerrar el programa
        s.bind((HOST,PORT))
        s.listen(0)
                
        logging.debug('El servidor está en línea y esperando conexiones...')        
        # Esperando conexiones entrantes constantemente
        while True:
            try:
                conn, addr = s.accept()                                               
                if activeConnections >= MAX_CONNECTIONS:
                    logging.debug('La cola de conexiones está llena')                                        
                    conn.close()                                                            
                else:
                    # Manejar cada conexion entrante en un subproceso
                    threading.Thread(target=handle_connection, args=(conn, addr)).start()
            except socket.error:
                logging.debug('La cola de conexiones está llena EXCEPT')
                conn.close()                
                
        


        
if __name__ == '__main__':
    ejecutarServidor()
        
