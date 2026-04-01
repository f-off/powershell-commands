# 🔧 PowerShell Commands Library

Biblioteca portable de comandos PowerShell para IT - 630+ comandos organizados por categoría.

## 📦 Contenido

| Archivo | Descripción |
|---------|-------------|
| `commands.py` | Aplicación principal con menú interactivo |
| `commands.db` | Base de datos SQLite con 630 comandos |
| `build.bat` | Script para compilar a .exe |
| `BUILD.md` | Instrucciones de compilación |

## 🚀 Uso

### Opción 1: Con Python
```bash
python commands.py
```

### Opción 2: Ejecutable (.exe)
1. Ejecutar `build.bat` (requiere Python instalado solo para compilar)
2. El `.exe` portable se crea en `dist/PowerShell-Commands.exe`
3. Copiar a cualquier Windows - no necesita nada instalado

## 📂 Categorías

- **Red**: Test-Connection, Get-NetIPAddress, Test-NetConnection, etc.
- **Disco**: Get-Volume, Get-ChildItem, Clear-RecycleBin, etc.
- **Usuarios**: Get-LocalUser, Get-LocalGroup, net user, etc.
- **Servicios**: Get-Service, Restart-Service, etc.
- **Sistema**: Get-ComputerInfo, Get-Process, gpupdate, etc.
- **Seguridad**: Get-WindowsUpdate, Get-FileHash, Get-NetFirewallRule, etc.
- **Hardware**: Get-WmiObject, Get-Disk, etc.
- **Diagnóstico**: sfc, dism, chkdsk, ipconfig, systeminfo, etc.
- **Red extendido**: Escaneo, DNS, DHCP, Firewall, WiFi, VPN, SNMP, Troubleshooting (560+ comandos)

## ✨ Características

- ✅ Búsqueda por categoría
- ✅ Búsqueda por texto
- ✅ Ver sintaxis y ejemplos
- ✅ Copiar al portapapeles
- ✅ Agregar comandos personalizados
- ✅ Portable: funciona sin instalación

## 📊 Stats

- **Total de comandos**: 630
- **Categorías**: 27
- **Tamaño de la app**: ~150 KB
- **Tamaño del ejecutable**: ~15-20 MB

## 🛠️ Construir .exe

```batch
# Automático
cd powershell-commands
build.bat

# Manual
pip install pyinstaller
pyinstaller --onefile --name "PowerShell-Commands" commands.py
```

## 📝 Notas

- Desarrollado para entornos de IT
- Comandos probados en Windows 10/11 / PowerShell 5.1+
- Compatible con PowerShell Core 7.x

---

Creado con 🦎 por Lagarto para Wanchankein
