# Instrucciones para generar el .exe

## Opcion 1: Script automatico (Recomendada)

1. En Windows, abri CMD o PowerShell en la carpeta `powershell-commands/`
2. Ejecuta: `build.bat`
3. Espera 1-2 minutos
4. Listo! El .exe estara en `dist/PowerShell-Commands.exe`

## Opcion 2: Manual

```cmd
pip install pyinstaller
pyinstaller --onefile --name "PowerShell-Commands" commands.py
```

El ejecutable se crea en `dist/PowerShell-Commands.exe`

## Caracteristicas del .exe

- ✅ Un solo archivo portable
- ✅ No requiere Python instalado
- ✅ Incluye los 630 comandos embebidos
- ✅ Tamano aproximado: 15-20 MB
- ✅ Funciona en Windows 10/11

## Distribucion

Copia `PowerShell-Commands.exe` a un pendrive o carpeta compartida.
No necesitas copiar ningun otro archivo.
