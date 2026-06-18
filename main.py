from app.serverProcess.tcpServer import ejecutarServidor as ejecutarServidor
from app.postProcess.postFiware import ejectutar_post as ejecutarPost
from models.cwtDataStore import cwt_data_store
import threading
import logging



def main():    
    #inicializar el datastore
    cwt_data_store()
    
    logging.basicConfig(level=logging.DEBUG)

    logging.debug("Entra el proceso de ejecutar server :s")

    # ejecutarServidor()
    threading.Thread(target=ejecutarServidor).start()

    logging.debug("Ejecutar POST :p")

    threading.Thread(target=ejecutarPost).start()
    
if __name__ == '__main__':
    main()
    
    