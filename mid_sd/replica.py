import zmq

PUERTO_RECEPCION = 15000
PUERTO_CONSULTA_REPLICA = 20000

def inicializar_sockets_replica():
    """Inicializa los sockets del servidor réplica."""
    contexto = zmq.Context()
    
    socket_recepcion = contexto.socket(zmq.PULL)
    socket_recepcion.bind(f"tcp://*:{PUERTO_RECEPCION}")
    
    socket_respuesta = contexto.socket(zmq.REP)
    socket_respuesta.bind(f"tcp://*:{PUERTO_CONSULTA_REPLICA}")
    
    return socket_recepcion, socket_respuesta

def manejar_replicacion(socket_recepcion, servicios):
    """Procesa los datos de replicación del servidor principal."""
    datos = socket_recepcion.recv_json()
    servicios[datos['nombre']] = datos['direccion']
    print(f"Servicio replicado: {datos['nombre']} en {datos['direccion']}")

def manejar_solicitud_consulta(socket_respuesta, servicios):
    """Procesa consultas de servicios cuando el servidor principal falla."""
    datos = socket_respuesta.recv_json()
    direccion = servicios.get(datos['nombre'])
    if direccion:
        socket_respuesta.send_json({'direccion': direccion})
        print(f"Consulta atendida por réplica: {datos['nombre']}")
    else:
        socket_respuesta.send_json({'error': 'no encontrado'})
        print(f"Servicio no encontrado en réplica: {datos['nombre']}")

def ejecutar_servidor_replica():
    """Ejecuta el servidor réplica de nombres."""
    socket_recepcion, socket_respuesta = inicializar_sockets_replica()
    servicios = {}
    
    print(f"Servidor réplica iniciado. Puertos: {PUERTO_RECEPCION} (replicación), {PUERTO_CONSULTA_REPLICA} (consulta)")
    
    poller = zmq.Poller()
    poller.register(socket_recepcion, zmq.POLLIN)
    poller.register(socket_respuesta, zmq.POLLIN)
    
    while True:
        sockets = dict(poller.poll())
        
        if socket_recepcion in sockets:
            manejar_replicacion(socket_recepcion, servicios)
        
        if socket_respuesta in sockets:
            manejar_solicitud_consulta(socket_respuesta, servicios)

if __name__ == "__main__":
    ejecutar_servidor_replica()