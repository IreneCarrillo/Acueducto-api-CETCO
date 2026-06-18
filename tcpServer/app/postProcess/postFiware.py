from models.cwtDataStore import cwt_data_store
from datetime import datetime, timedelta
import time
import requests
import logging


rutaUserBack = 'https://presionesacueducto.com.co/back'
rutaFiwareBack = 'http://52.22.232.46:7896/iot/d?k=24351059ada00ec28c99f1915f7cfd10&'
  
appJson = 'application/json'    

def login():
    logging.debug('post X AcTuAliZaDo :|')

    body_user_login = {
        "username": "operario",
        "password": "0p3r4r10_U53r202"
    }
    body_login_token = {}

    # EL ERROR ESTA ACA EN LA SIGUIENTE LINEA
    response_authorization = requests.post(rutaUserBack+'/authorization', json=body_user_login).json()     
    # logging.debug(response_authorization)   
    
    if response_authorization['status']:
        logging.debug ('Login exitoso')
        # logging.debug(response_authorization['data']['authorization_code'])
        body_login_token = {
            "authorization_code": response_authorization['data']['authorization_code']
        }
        response_token_post = requests.post(rutaUserBack+'/token', json=body_login_token).json()
        access_token = response_token_post['data']['access_token']
        
        if response_token_post['status']:
            header_token = {
                "Content-Type": appJson,
                "x-access-token": access_token                
            }
            return header_token
        else:
            header_token = {
                "Content-Type": appJson,
                "x-access-token": ''
            }
            return header_token
    else:
        logging.debug ('Login fallido')
        header_token = {
            "Content-Type": appJson,
            "x-access-token": ''
        }
        return header_token
        

def ejectutar_post():                                    
    header_token = login()

    if header_token['x-access-token'] != '':
        while True:
            
            logging.debug('****************ejecutando post*****************')
            logging.debug (cwtDataStore.dataStore)
            for data in range(len(cwtDataStore.dataStore)):
                logging.debug('------------postFiware dataStore['+str(data)+']------------')      
                logging.debug(cwtDataStore.dataStore[data].deviceId)
                logging.debug(cwtDataStore.dataStore[data].bateria)
                logging.debug(cwtDataStore.dataStore[data].presion)
                logging.debug(cwtDataStore.dataStore[data].estado)
                logging.debug(cwtDataStore.dataStore[data].nivel)
                logging.debug(cwtDataStore.dataStore[data].fechaHora)
                logging.debug('----------------------------------------')
            
            if len(cwt_data_store.data_store) > 0:               
                logging.debug('------------postFiware dataStore[0]------------')
                date = datetime.now() - timedelta(hours=5)
                formatted_date_show = date.strftime("%Y-%m-%d %H:%M:%S")
                logging.debug('Dato a procesar(Id dispositivo): {} - {}'.format(cwt_data_store.data_store[0].device_id, formatted_date_show))
                logging.debug( 'Zona recibida: {}'.format(cwt_data_store.data_store[0].zona))
                if cwt_data_store.data_store[0].device_id == '10000003':
                    device_get = requests.get(rutaUserBack+'/v2/entitie/DeviceAcueductoINSITEL:'+cwt_data_store.data_store[0].device_id, headers=header_token).json()
                else:
                    device_get = requests.get(rutaUserBack+'/v2/entitie/DeviceAcueductoBPS:'+cwt_data_store.data_store[0].device_id, headers=header_token).json()
                
                # logging.debug (deviceGetTest)
                if device_get['status']:
                    logging.debug('El dispositivo existe, se posteara la informacion')
                    date_str = 'd='+cwt_data_store.data_store[0].fecha_hora+'|'
                    batt_str = 'bat|'+cwt_data_store.data_store[0].bateria+'|'
                    pres_str = 'pres|'+cwt_data_store.data_store[0].presion+'|'
                    est_str = 'est|'+cwt_data_store.data_store[0].estado+'|'
                    niv_str = 'niv|'+cwt_data_store.data_store[0].nivel+'&'
                    id_str = 'i='+cwt_data_store.data_store[0].device_id
                    
                    url_post_fiware = rutaFiwareBack+date_str+batt_str+pres_str+est_str+niv_str+id_str
                    logging.debug(url_post_fiware)
                    
                    post_fiware = requests.post(url_post_fiware)
                    logging.debug(post_fiware)
                    # Verificar <Response [200]>
                    if post_fiware.status_code == 200:
                        logging.debug ('Se posteo correctamente')
                        
                    
                    
                    cwt_data_store.data_store.popleft()                    
                    logging.debug ('Datos restantes: {}'.format(len(cwt_data_store.data_store)))
                else:
                    check_token = device_get['info'].split()
                    if 'Token' in check_token or 'token' in check_token:
                        logging.debug ('El token expiro, se procede a renovar')
                        header_token = login()
                    else:
                        logging.debug ('No se pudo confirmar si el dispositivo existe, no se posteara la informacion')                
                
                logging.debug('----------------------------------------')
            # else:
                # logging.debug ('No hay datos en el dataStore')            
            # delay
            # logging.debug('****************fin post*****************')
            time.sleep(10)
    else:
        logging.debug ('No se pudo obtener el token, no se posteara la informacion')
    
    
    
