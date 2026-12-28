def classFactory(iface):
    from .plugin import ServingTerminalPoints
    return ServingTerminalPoints(iface)
