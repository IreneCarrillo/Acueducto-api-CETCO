from typing import List
from collections import deque

class cwt_data_store:
    data_store = deque()
    def __init__(self):        
        self.data_store: deque[cwt_data_store]= deque()
        
        
class cwt_data_model:
    #Crear un objeto de tipo cwtDataModel
    def __init__(self ):    
        self.device_id: str = ''
        self.bateria: str = ''
        self.presion: str = ''
        self.estado: str = ''
        self.nivel: str = ''
        self.fecha_hora: str = ''
        self.zona: str = ''

        self.zone: str = ''
        self.temp1: str = ''
        self.temp2: str = ''
        self.temp3: str = ''
        self.temp4: str = ''
        self.temp5: str = ''
        self.temp6: str = ''
        self.temp7: str = ''
        self.temp8: str = ''
        
        
    
    
        
        
#Anotacion:
#http://52.22.232.46:7896/iot/d?k=07eb044f4e517bbd18dae5ce5ed4e1ea&d=2023-04-19T12:30:00|bat|129|pres|168|est|0|niv|0&i=829780
