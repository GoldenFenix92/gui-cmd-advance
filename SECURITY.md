# Política de Seguridad — GUI CMD Advance

## Principios de Seguridad del Proyecto

Dado que **GUI CMD Advance** ejecuta herramientas administrativas nativas de Windows (discos, RAM, red, permisos y archivos), el proyecto implementa múltiples capas de defensa:

1. **Transparencia Open Source:** todo el código fuente es auditable; no incluye telemetría oculta ni recolección de datos personales.
2. **Protección de Discos de Sistema:** todos los comandos destructivos de almacenamiento (`Formatear`, `Clear-Disk`, `Initialize-Disk`, `New-Partition`, `Offline`, `Quitar Letra`, `Surface Scanner Remap`) validan `IsSystem` / `IsBoot` y bloquean cualquier operación sobre la unidad del sistema operativo.
3. **Protección de Rutas Críticas:** `SDelete` bloquea raíces de unidad (`C:\`), `C:\Windows`, `Program Files`, `Users` y perfiles críticos.
4. **Cifrado Local de Credenciales IA:** las claves API se protegen mediante **Windows DPAPI** (`CryptProtectData`) y los respaldos `.aivault` se cifran con contraseña del usuario.
5. **Confirmaciones Explícitas:** toda acción con nivel `caution` o `danger` exige confirmación previa en diálogo modal antes de ejecutarse.

---

## Reportar una Vulnerabilidad

Si descubres una vulnerabilidad de seguridad (por ejemplo, inyección de comandos en argumentos, bypass de guardias de disco/ruta o exposición de credenciales):

1. **No abras un Issue público** con detalles explotables.
2. Utiliza la pestaña **Security → Report a vulnerability** (*Private Vulnerability Reporting*) en GitHub, o contacta directamente al mantenedor del repositorio.
3. Incluye pasos mínimos para reproducir el problema, versión afectada (`VERSION`) y el impacto esperado.

Nos comprometemos a evaluar el reporte y publicar una corrección lo antes posible.
