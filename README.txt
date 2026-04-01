#!/usr/bin/env python3
"""
Biblioteca de Comandos PowerShell - IT
Versión Portable

EJECUCIÓN:
- Windows: Doble clic en "commands.py" o ejecutar "python commands.py"
- Linux/Mac: python3 commands.py

CARACTERÍSTICAS:
✓ Base de datos SQLite embebida (no requiere instalación)
✓ Búsqueda por categoría o texto
✓ 30+ comandos predefinidos
✓ Copiar al portapapeles con un clic
✓ Portable: un solo archivo, funciona sin instalación

COMANDOS INCLUIDOS:
• Red: Test-Connection, Get-NetIPAddress, Test-NetConnection, etc.
• Disco: Get-Volume, Get-ChildItem, Get-PSDrive, etc.
• Usuarios: Get-LocalUser, Get-LocalGroup, net user
• Servicios: Get-Service, Restart-Service, Set-Service
• Sistema: Get-ComputerInfo, Get-Process, Get-EventLog, gpupdate
• Seguridad: Get-WindowsUpdate, Get-FileHash, Get-NetFirewallRule
• Hardware: Get-WmiObject, Get-Disk
• Diagnóstico: sfc, dism, chkdsk, ipconfig, tasklist, systeminfo

USO:
1. Ejecutar el script
2. Seleccionar opción del menú
3. Buscar comandos por categoría o texto
4. Ver detalles del comando
5. Copiar al portapapeles (opción 'c')

El script crea automáticamente commands.db (SQLite) en la primera ejecución.

AUTOR: Lagarto
FECHA: 2026-03-31
"""
