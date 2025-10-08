import zmq

PUERTO_REGISTRO = 13000
PUERTO_CONSULTA = 14000
PUERTO_REPLICA = 15000

def inicializar_sockets():
    """Inicializa y configura los sockets del servidor principal."""
    contexto = zmq.Context()
    
    socket_registro = contexto.socket(zmq.REP)
    socket_registro.bind(f"tcp://*:{PUERTO_REGISTRO}")
    
    socket_consulta = contexto.socket(zmq.REP)
    socket_consulta.bind(f"tcp://*:{PUERTO_CONSULTA}")
    
    socket_replica = contexto.socket(zmq.PUSH)
    socket_replica.connect(f"tcp://localhost:{PUERTO_REPLICA}")
    
    return socket_registro, socket_consulta, socket_replica

def manejar_registro_servicio(socket_registro, socket_replica, servicios):
    """Procesa el registro de un nuevo servicio y lo replica."""
    datos = socket_registro.recv_json()
    nombre = datos['nombre']
    direccion = datos['direccion']
    servicios[nombre] = direccion
    socket_replica.send_json(datos)
    socket_registro.send_json({'estado': 'registrado'})
    print(f"Servicio registrado: {nombre} en {direccion}")

def manejar_consulta_servicio(socket_consulta, servicios):
    """Procesa consultas de ubicación de servicios."""
    datos = socket_consulta.recv_json()
    nombre = datos['nombre']
    direccion = servicios.get(nombre)
    if direccion:
        socket_consulta.send_json({'direccion': direccion})
        print(f"Consulta exitosa: {nombre} ubicado en {direccion}")
    else:
        socket_consulta.send_json({'error': 'no encontrado'})
        print(f"Consulta fallida: servicio {nombre} no encontrado")

def ejecutar_servidor_principal():
    """Ejecuta el servidor principal de nombres."""
    socket_registro, socket_consulta, socket_replica = inicializar_sockets()
    servicios = {}
    
    print(f"Servidor principal iniciado. Puertos: {PUERTO_REGISTRO} (registro), {PUERTO_CONSULTA} (consulta)")
    
    poller = zmq.Poller()
    poller.register(socket_registro, zmq.POLLIN)
    poller.register(socket_consulta, zmq.POLLIN)
    
    while True:
        sockets = dict(poller.poll())
        
        if socket_registro in sockets:
            manejar_registro_servicio(socket_registro, socket_replica, servicios)
        
        if socket_consulta in sockets:
            manejar_consulta_servicio(socket_consulta, servicios)

if __name__ == "__main__":
    ejecutar_servidor_principal()