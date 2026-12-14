def rol_usuario(usuario):

    if usuario.groups.filter(name='barista').exists():
        return 'barista'

    if usuario.is_staff:
        return 'encargado'

    return 'cliente'


def gestiona_pedidos(usuario):

    return rol_usuario(usuario) in (
        'encargado',
        'barista'
    )