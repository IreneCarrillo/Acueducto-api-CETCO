

class cwt_data:
    def __init__(self, device_id, info, digital_out_channels, digital_outputs, temperature_status, temperature, digital_in_channels, digital_inputs, analog_in_channels, analog_status, analog_values, date_hour ):
        self.device_id = device_id
        self.info = info
        self.zona = ''
        self.digital_out_channels = digital_out_channels
        self.digital_outputs = digital_outputs
        self.temperature_status = temperature_status
        self.temperature = temperature
        self.digital_in_channels = digital_in_channels
        self.digital_inputs = digital_inputs
        self.analog_in_channels = analog_in_channels
        self.analog_status = analog_status
        self.analog_values = analog_values
        self.date_hour = ''
        
