#!/usr/bin/env python3
"""
Biblioteca de Comandos PowerShell para IT
Portable - Buscador por categorías y texto
"""

import sqlite3
import os
import sys
from datetime import datetime

# Colores para terminal
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    WARNING = '\033[93m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    END = '\033[0m'

def init_db():
    """Inicializar base de datos con comandos predefinidos"""
    conn = sqlite3.connect('commands.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS commands (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            description TEXT,
            command TEXT NOT NULL,
            example TEXT,
            tags TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Comandos predefinidos
    comandos = [
        # RED
        ("Test-Connection", "Red", "Ping avanzado con más detalles", 
         "Test-Connection -ComputerName SERVIDOR -Count 4", 
         "Test-Connection -ComputerName 192.168.1.1 -Count 4", 
         "ping,conectividad,red"),
        
        ("Get-NetIPAddress", "Red", "Muestra IPs configuradas",
         "Get-NetIPAddress | Select-Object IPAddress, InterfaceAlias",
         "Get-NetIPAddress | Where-Object {$_.AddressFamily -eq 'IPv4'}",
         "ip,ipconfig,red,ipv4"),
        
        ("Test-NetConnection", "Red", "Test de puertos y conectividad",
         "Test-NetConnection -ComputerName SERVIDOR -Port PUERTO",
         "Test-NetConnection -ComputerName google.com -Port 443",
         "port,puerto,test,red"),
        
        ("Get-NetRoute", "Red", "Muestra tabla de rutas",
         "Get-NetRoute -AddressFamily IPv4 | Select-Object DestinationPrefix, NextHop, RouteMetric",
         "Get-NetRoute | Where-Object {$_.DestinationPrefix -eq '0.0.0.0/0'}",
         "rutas,gateway,red"),
        
        ("Resolve-DnsName", "Red", "Resolución DNS",
         "Resolve-DnsName -Name DOMINIO",
         "Resolve-DnsName -Name google.com -Type A",
         "dns,resolucion,nslookup"),
        
        ("Get-NetAdapter", "Red", "Información de adaptadores de red",
         "Get-NetAdapter | Select-Object Name, Status, LinkSpeed",
         "Get-NetAdapter | Where-Object {$_.Status -eq 'Up'}",
         "adaptadores,ethernet,wifi,red"),
        
        # DISCO
        ("Get-Volume", "Disco", "Información de discos y espacio",
         "Get-Volume | Select-Object DriveLetter, FileSystemLabel, SizeRemaining, Size",
         "Get-Volume | Where-Object {$_.DriveLetter -eq 'C'}",
         "disco,espacio,storage"),
        
        ("Get-ChildItem", "Disco", "Listar archivos con detalles",
         "Get-ChildItem -Path RUTA -Recurse | Select-Object Name, Length, LastWriteTime",
         "Get-ChildItem -Path C:\\Temp | Where-Object {$_.Length -gt 100MB}",
         "archivos,listar,espacio"),
        
        ("Get-PSDrive", "Disco", "Muestra drives disponibles",
         "Get-PSDrive | Where-Object {$_.Provider -like 'FileSystem'}",
         "Get-PSDrive C | Select-Object Used, Free",
         "drives,unidades,espacio"),
        
        ("Clear-RecycleBin", "Disco", "Vaciar papelera",
         "Clear-RecycleBin -Confirm:$false",
         "Clear-RecycleBin -DriveLetter C -Confirm:$false",
         "papelera,limpieza,espacio"),
        
        # USUARIOS
        ("Get-LocalUser", "Usuarios", "Listar usuarios locales",
         "Get-LocalUser | Select-Object Name, Enabled, LastLogon",
         "Get-LocalUser | Where-Object {$_.Enabled -eq $true}",
         "usuarios,locales,cuentas"),
        
        ("Get-LocalGroup", "Usuarios", "Listar grupos locales",
         "Get-LocalGroup | Select-Object Name, Description",
         "Get-LocalGroupMember -Group 'Administrators'",
         "grupos,administradores,seguridad"),
        
        ("net user", "Usuarios", "Comando clásico para usuarios",
         "net user USERNAME /domain",
         "net user USERNAME /active:yes",
         "usuario,activar,dominio"),
        
        # SERVICIOS
        ("Get-Service", "Servicios", "Listar y gestionar servicios",
         "Get-Service | Select-Object Name, Status, StartType",
         "Get-Service -Name 'spooler' | Restart-Service",
         "servicios,spooler,impresion"),
        
        ("Restart-Service", "Servicios", "Reiniciar un servicio",
         "Restart-Service -Name 'NOMBRE_SERVICIO' -Force",
         "Restart-Service -Name 'BITS' -Force",
         "reiniciar,servicio,administracion"),
        
        ("Set-Service", "Servicios", "Cambiar configuración de servicio",
         "Set-Service -Name 'NOMBRE' -StartupType Automatic",
         "Set-Service -Name 'wuauserv' -StartupType Disabled",
         "servicio,inicio,automatico,disabled"),
        
        # SISTEMA
        ("Get-ComputerInfo", "Sistema", "Información completa del sistema",
         "Get-ComputerInfo | Select-Object WindowsProductName, WindowsVersion, TotalPhysicalMemory",
         "Get-ComputerInfo | Select-Object CsProcessors, CsSystemType",
         "info,sistema,windows,hardware"),
        
        ("Get-Process", "Sistema", "Monitoreo de procesos",
         "Get-Process | Select-Object Name, CPU, WorkingSet | Sort-Object CPU -Descending | Select-Object -First 10",
         "Get-Process -Name 'chrome' | Stop-Process -Force",
         "procesos,cpu,memoria,matar"),
        
        ("Get-EventLog", "Sistema", "Consultar logs de sistema",
         "Get-EventLog -LogName System -Newest 10",
         "Get-EventLog -LogName Application -EntryType Error -Newest 20",
         "logs,errores,sistema,eventos"),
        
        ("Restart-Computer", "Sistema", "Reiniciar equipo",
         "Restart-Computer -Force",
         "Restart-Computer -ComputerName SERVIDOR -Force",
         "reiniciar,apagar,remoto"),
        
        ("gpupdate", "Sistema", "Actualizar políticas de grupo",
         "gpupdate /force",
         "gpupdate /sync /force",
         "gpo,politicas,dominio"),
        
        # SEGURIDAD
        ("Get-WindowsUpdate", "Seguridad", "Ver actualizaciones pendientes",
         "Get-WindowsUpdate -AcceptAll -AutoReboot",
         "Get-WindowsUpdate -KBArticleID 'KB5005565'",
         "actualizaciones,updates,parches"),
        
        ("Test-FileIntegrity", "Seguridad", "Verificar integridad de archivos",
         "Get-FileHash -Path ARCHIVO -Algorithm SHA256",
         "Get-FileHash -Path 'C:\\archivo.exe' | Select-Object Hash",
         "hash,integridad,checksum,seguridad"),
        
        ("Get-NetFirewallRule", "Seguridad", "Ver reglas de firewall",
         "Get-NetFirewallRule | Where-Object {$_.Enabled -eq 'True'} | Select-Object DisplayName, Direction, Action",
         "Get-NetFirewallRule -DisplayName '*Remote*'",
         "firewall,reglas,seguridad"),
        
        # HARDWARE
        ("Get-WmiObject", "Hardware", "Información WMI del sistema",
         "Get-WmiObject -Class Win32_ComputerSystem | Select-Object Manufacturer, Model, TotalPhysicalMemory",
         "Get-WmiObject -Class Win32_Processor | Select-Object Name, NumberOfCores",
         "wmi,hardware,procesador,memoria"),
        
        ("Get-Disk", "Hardware", "Información de discos físicos",
         "Get-Disk | Select-Object Number, FriendlyName, Size, HealthStatus",
         "Get-Disk | Where-Object {$_.IsSystem -eq $true}",
         "disco,hdd,ssd,almacenamiento"),
        
        # DIAGNÓSTICO
        ("sfc", "Diagnóstico", "System File Checker - reparar archivos de sistema",
         "sfc /scannow",
         "sfc /verifyonly",
         "reparacion,sistema,corrupto"),
        
        ("dism", "Diagnóstico", "Deployment Image Servicing",
         "DISM /Online /Cleanup-Image /CheckHealth",
         "DISM /Online /Cleanup-Image /RestoreHealth",
         "reparacion,imagen,sistema"),
        
        ("chkdsk", "Diagnóstico", "Verificar disco",
         "chkdsk C: /f",
         "chkdsk D: /f /r /x",
         "disco,errores,reparar"),
        
        ("ipconfig", "Diagnóstico", "Configuración de red clásica",
         "ipconfig /all",
         "ipconfig /flushdns",
         "red,dns,configuracion"),
        
        ("tasklist", "Diagnóstico", "Lista de procesos",
         "tasklist /v",
         "tasklist | findstr 'chrome'",
         "procesos,aplicaciones"),
        
        ("systeminfo", "Diagnóstico", "Información completa del sistema",
         "systeminfo",
         "systeminfo | findstr 'Boot Time'",
         "info,sistema,diagnostico"),
        
        # RED - ESCANEO
        ("Test-Connection -b", "Red - Escaneo", "Ping continuo hasta detenerlo",
         "Test-Connection -ComputerName SERVIDOR -Continuous",
         "Test-Connection -ComputerName 192.168.1.1 -Continuous",
         "ping,continuo,monitoreo"),
        
        ("Test-Connection -f", "Red - Escaneo", "Ping sin resolver nombres (más rápido)",
         "Test-Connection -ComputerName IP -Count 4 -DontResolve",
         "Test-Connection -ComputerName 192.168.1.1 -Count 4 -DontResolve",
         "ping,rapido,ip"),
        
        ("Test-NetConnection -CommonTCPPort", "Red - Escaneo", "Test de puertos comunes",
         "Test-NetConnection -ComputerName SERVIDOR -CommonTCPPort HTTP",
         "Test-NetConnection -ComputerName 192.168.1.1 -CommonTCPPort HTTPS",
         "puerto,test,http,https"),
        
        ("Test-NetConnection -TraceRoute", "Red - Escaneo", "Traceroute moderno",
         "Test-NetConnection -ComputerName google.com -TraceRoute",
         "Test-NetConnection -ComputerName 8.8.8.8 -TraceRoute",
         "tracert,rutas,saltos"),
        
        ("Test-NetConnection -InformationLevel", "Red - Escaneo", "Test detallado de conectividad",
         "Test-NetConnection -ComputerName SERVIDOR -InformationLevel Detailed",
         "Test-NetConnection -ComputerName 192.168.1.1 -InformationLevel Detailed",
         "conectividad,detalles,diagnostico"),
        
        ("Test-Connection -Source", "Red - Escaneo", "Ping desde interfaz específica",
         "Test-Connection -ComputerName DESTINO -SourceAddress IP_ORIGEN",
         "Test-Connection -ComputerName 8.8.8.8 -SourceAddress 192.168.1.100",
         "ping,interfaz,origen"),
        
        ("Test-Connection -IPv4", "Red - Escaneo", "Forzar ping por IPv4",
         "Test-Connection -ComputerName DESTINO -IPv4",
         "Test-Connection -ComputerName google.com -IPv4",
         "ping,ipv4,forzar"),
        
        ("Test-Connection -IPv6", "Red - Escaneo", "Forzar ping por IPv6",
         "Test-Connection -ComputerName DESTINO -IPv6",
         "Test-Connection -ComputerName google.com -IPv6",
         "ping,ipv6,forzar"),
        
        ("Get-NetNeighbor", "Red - Escaneo", "Ver tabla ARP",
         "Get-NetNeighbor | Select-Object IPAddress, LinkLayerAddress, State",
         "Get-NetNeighbor | Where-Object {$_.State -eq 'Reachable'}",
         "arp,mac,tabla"),
        
        ("Get-NetNeighbor -Invalid", "Red - Escaneo", "Ver entradas ARP inválidas",
         "Get-NetNeighbor | Where-Object {$_.State -eq 'Unreachable'}",
         "Get-NetNeighbor | Where-Object {$_.State -eq 'Invalid'}",
         "arp,errores,limpieza"),
        
        ("Clear-NetNeighbor", "Red - Escaneo", "Limpiar caché ARP",
         "Clear-NetNeighbor -IPAddress IP_ADDRESS",
         "Clear-NetNeighbor -IPAddress 192.168.1.50",
         "arp,limpiar,reset"),
        
        ("Get-NetTCPConnection", "Red - Escaneo", "Ver conexiones TCP activas",
         "Get-NetTCPConnection | Select-Object LocalAddress, LocalPort, RemoteAddress, RemotePort, State",
         "Get-NetTCPConnection | Where-Object {$_.State -eq 'Established'}",
         "tcp,conexiones,puertos"),
        
        ("Get-NetTCPConnection -Listening", "Red - Escaneo", "Ver puertos en escucha",
         "Get-NetTCPConnection -State Listen | Select-Object LocalPort, OwningProcess",
         "Get-NetTCPConnection -State Listen | Group-Object LocalPort",
         "puertos,listening,escucha"),
        
        ("Get-NetUDPEndpoint", "Red - Escaneo", "Ver puertos UDP en uso",
         "Get-NetUDPEndpoint | Select-Object LocalAddress, LocalPort, OwningProcess",
         "Get-NetUDPEndpoint | Where-Object {$_.LocalPort -eq 53}",
         "udp,puertos,endpoints"),
        
        ("Get-Process -Id", "Red - Escaneo", "Ver proceso dueño de puerto",
         "Get-Process -Id (Get-NetTCPConnection -LocalPort PUERTO).OwningProcess",
         "Get-Process -Id (Get-NetTCPConnection -LocalPort 443).OwningProcess",
         "proceso,puerto,dueño"),
        
        ("Test-NetConnection -Port", "Red - Escaneo", "Test de puerto específico",
         "Test-NetConnection -ComputerName SERVIDOR -Port PUERTO",
         "Test-NetConnection -ComputerName 192.168.1.1 -Port 3389",
         "puerto,test,conectividad"),
        
        ("Test-NetConnection Multiple", "Red - Escaneo", "Escanear múltiples puertos",
         "1-1000 | ForEach-Object { Test-NetConnection -ComputerName IP -Port $_ -InformationLevel Quiet }",
         "80,443,3389,8080 | ForEach-Object { Test-NetConnection -ComputerName 192.168.1.1 -Port $_ }",
         "escaneo,puertos,multiple"),
        
        ("Get-NetFirewallPortFilter", "Red - Escaneo", "Ver puertos en reglas firewall",
         "Get-NetFirewallPortFilter | Select-Object Protocol, LocalPort, RemotePort",
         "Get-NetFirewallPortFilter | Where-Object {$_.Protocol -eq 'TCP'}",
         "firewall,puertos,reglas"),
        
        ("Get-NetFirewallAddressFilter", "Red - Escaneo", "Ver IPs en reglas firewall",
         "Get-NetFirewallAddressFilter | Select-Object RemoteAddress, Direction",
         "Get-NetFirewallAddressFilter | Where-Object {$_.RemoteAddress -ne 'Any'}",
         "firewall,ips,reglas"),
        
        ("Get-NetFirewallApplicationFilter", "Red - Escaneo", "Ver apps en reglas firewall",
         "Get-NetFirewallApplicationFilter | Select-Object Program, Package",
         "Get-NetFirewallApplicationFilter | Where-Object {$_.Program -ne 'Any'}",
         "firewall,aplicaciones,reglas"),
        
        # RED - DNS
        ("Get-DnsClient", "Red - DNS", "Ver configuración DNS cliente",
         "Get-DnsClient | Select-Object InterfaceAlias, ConnectionSpecificSuffix",
         "Get-DnsClient | Format-Table -AutoSize",
         "dns,cliente,configuracion"),
        
        ("Get-DnsClientServerAddress", "Red - DNS", "Ver servidores DNS configurados",
         "Get-DnsClientServerAddress -AddressFamily IPv4 | Select-Object InterfaceAlias, ServerAddresses",
         "Get-DnsClientServerAddress | Where-Object {$_.ServerAddresses -ne '0.0.0.0'}",
         "dns,servidores,ipv4"),
        
        ("Resolve-DnsName -Type", "Red - DNS", "Consulta DNS por tipo de registro",
         "Resolve-DnsName -Name DOMINIO -Type MX",
         "Resolve-DnsName -Name google.com -Type MX",
         "dns,mx,registro"),
        
        ("Resolve-DnsName -A", "Red - DNS", "Consulta registro A",
         "Resolve-DnsName -Name DOMINIO -Type A",
         "Resolve-DnsName -Name google.com -Type A",
         "dns,a,ipv4"),
        
        ("Resolve-DnsName -AAAA", "Red - DNS", "Consulta registro AAAA (IPv6)",
         "Resolve-DnsName -Name DOMINIO -Type AAAA",
         "Resolve-DnsName -Name google.com -Type AAAA",
         "dns,aaaa,ipv6"),
        
        ("Resolve-DnsName -CNAME", "Red - DNS", "Consulta registro CNAME",
         "Resolve-DnsName -Name DOMINIO -Type CNAME",
         "Resolve-DnsName -Name www.google.com -Type CNAME",
         "dns,cname,alias"),
        
        ("Resolve-DnsName -TXT", "Red - DNS", "Consulta registro TXT (SPF, DKIM)",
         "Resolve-DnsName -Name DOMINIO -Type TXT",
         "Resolve-DnsName -Name google.com -Type TXT",
         "dns,txt,spf,dkim"),
        
        ("Resolve-DnsName -SRV", "Red - DNS", "Consulta registro SRV (servicios)",
         "Resolve-DnsName -Name _ldap._tcp.DOMINIO -Type SRV",
         "Resolve-DnsName -Name _ldap._tcp.dc._msdcs.contoso.com -Type SRV",
         "dns,srv,servicios,active directory"),
        
        ("Resolve-DnsName -PTR", "Red - DNS", "Consulta DNS inversa (IP a nombre)",
         "Resolve-DnsName -Name IP -Type PTR",
         "Resolve-DnsName -Name 8.8.8.8 -Type PTR",
         "dns,ptr,inversa"),
        
        ("Resolve-DnsName -Server", "Red - DNS", "Consultar DNS específico",
         "Resolve-DnsName -Name DOMINIO -Server DNS_SERVER",
         "Resolve-DnsName -Name google.com -Server 8.8.8.8",
         "dns,server,especifico"),
        
        ("Clear-DnsClientCache", "Red - DNS", "Limpiar caché DNS local",
         "Clear-DnsClientCache",
         "Clear-DnsClientCache; Resolve-DnsName google.com",
         "dns,cache,limpiar,flushdns"),
        
        ("Get-DnsClientCache", "Red - DNS", "Ver caché DNS local",
         "Get-DnsClientCache | Select-Object Entry, EntryType, Data",
         "Get-DnsClientCache | Where-Object {$_.EntryType -eq 'A'}",
         "dns,cache,ver"),
        
        ("Register-DnsClient", "Red - DNS", "Forzar registro DNS dinámico",
         "Register-DnsClient",
         "Register-DnsClient -InterfaceAlias Ethernet",
         "dns,registro,dinamico"),
        
        ("ipconfig /registerdns", "Red - DNS", "Registrar DNS desde CMD",
         "ipconfig /registerdns",
         "ipconfig /registerdns && ipconfig /flushdns",
         "dns,registro,cmd"),
        
        ("Test-DnsServer", "Red - DNS", "Testear servidor DNS (si módulo DNS instalado)",
         "Invoke-DnsServerDiagnostic -NameServer IP_DNS",
         "Invoke-DnsServerDiagnostic -NameServer 192.168.1.1",
         "dns,server,test"),
        
        ("nslookup", "Red - DNS", "Consulta DNS clásica",
         "nslookup DOMINIO",
         "nslookup google.com 8.8.8.8",
         "dns,nslookup,clasico"),
        
        ("nslookup -type", "Red - DNS", "Consulta DNS por tipo",
         "nslookup -type=MX DOMINIO",
         "nslookup -type=MX google.com",
         "dns,mx,nslookup"),
        
        ("nslookup interactive", "Red - DNS", "NSlookup modo interactivo",
         "nslookup\n> server 8.8.8.8\n> google.com",
         "nslookup\n> set type=MX\n> google.com",
         "dns,interactivo,nslookup"),
        
        # RED - DHCP
        ("Get-DhcpServerv4Scope", "Red - DHCP", "Ver scopes DHCP (servidor)",
         "Get-DhcpServerv4Scope | Select-Object ScopeId, Name, State",
         "Get-DhcpServerv4Scope | Where-Object {$_.State -eq 'Active'}",
         "dhcp,scope,servidor"),
        
        ("Get-DhcpServerv4Lease", "Red - DHCP", "Ver leases DHCP activas",
         "Get-DhcpServerv4Lease -ScopeId SCOPE | Select-Object IPAddress, ClientId, HostName",
         "Get-DhcpServerv4Lease -ScopeId 192.168.1.0 -IPAddress 192.168.1.50",
         "dhcp,lease,clientes"),
        
        ("Get-DhcpServerv4Lease -All", "Red - DHCP", "Ver todos los leases",
         "Get-DhcpServerv4Lease -All | Where-Object {$_.AddressState -eq 'Active'}",
         "Get-DhcpServerv4Lease -All | Group-Object ScopeId",
         "dhcp,lease,todos"),
        
        ("Add-DhcpServerv4Lease", "Red - DHCP", "Crear reserva DHCP",
         "Add-DhcpServerv4Lease -ScopeId SCOPE -IPAddress IP -ClientId MAC -HostName NOMBRE",
         "Add-DhcpServerv4Lease -ScopeId 192.168.1.0 -IPAddress 192.168.1.100 -ClientId '00-11-22-33-44-55'",
         "dhcp,reserva,estatica"),
        
        ("Remove-DhcpServerv4Lease", "Red - DHCP", "Eliminar lease DHCP",
         "Remove-DhcpServerv4Lease -IPAddress IP_ADDRESS",
         "Remove-DhcpServerv4Lease -IPAddress 192.168.1.50",
         "dhcp,eliminar,lease"),
        
        ("Get-DhcpServerv4OptionDefinition", "Red - DHCP", "Ver opciones DHCP configuradas",
         "Get-DhcpServerv4OptionDefinition | Select-Object OptionId, Name, DefaultValue",
         "Get-DhcpServerv4OptionDefinition | Where-Object {$_.OptionId -in @(3,6,15)}",
         "dhcp,opciones,gateway,dns"),
        
        ("Set-DhcpServerv4OptionValue", "Red - DHCP", "Configurar opción DHCP",
         "Set-DhcpServerv4OptionValue -ScopeId SCOPE -OptionId ID -Value VALOR",
         "Set-DhcpServerv4OptionValue -ScopeId 192.168.1.0 -OptionId 6 -Value '192.168.1.1,192.168.1.2'",
         "dhcp,opcion,dns,gateway"),
        
        ("Get-DhcpServerStatistics", "Red - DHCP", "Estadísticas del servidor DHCP",
         "Get-DhcpServerStatistics | Select-Object ScopeId, InUse, Available, PercentageInUse",
         "Get-DhcpServerStatistics | Where-Object {$_.PercentageInUse -gt 80}",
         "dhcp,estadisticas,uso"),
        
        ("ipconfig /release", "Red - DHCP", "Liberar IP DHCP (cliente)",
         "ipconfig /release",
         "ipconfig /release Ethernet",
         "dhcp,liberar,cliente"),
        
        ("ipconfig /renew", "Red - DHCP", "Renovar IP DHCP (cliente)",
         "ipconfig /renew",
         "ipconfig /renew Ethernet",
         "dhcp,renew,cliente"),
        
        ("ipconfig /showclassid", "Red - DHCP", "Ver class ID DHCP",
         "ipconfig /showclassid *",
         "ipconfig /showclassid Ethernet",
         "dhcp,classid,cliente"),
        
        ("ipconfig /setclassid", "Red - DHCP", "Configurar class ID DHCP",
         "ipconfig /setclassid ADAPTER CLASS_ID",
         "ipconfig /setclassid Ethernet MyCustomClass",
         "dhcp,classid,configurar"),
        
        # RED - FIREWALL
        ("Get-NetFirewallRule -All", "Red - Firewall", "Ver todas las reglas firewall",
         "Get-NetFirewallRule | Select-Object DisplayName, Enabled, Direction, Action, Profile",
         "Get-NetFirewallRule | Where-Object {$_.Enabled -eq $true -and $_.Action -eq 'Block'}",
         "firewall,reglas,todas"),
        
        ("Get-NetFirewallRule -Inbound", "Red - Firewall", "Ver reglas de entrada",
         "Get-NetFirewallRule -Direction Inbound | Select-Object DisplayName, Enabled, Action",
         "Get-NetFirewallRule -Direction Inbound | Where-Object {$_.Action -eq 'Allow'}",
         "firewall,inbound,entrada"),
        
        ("Get-NetFirewallRule -Outbound", "Red - Firewall", "Ver reglas de salida",
         "Get-NetFirewallRule -Direction Outbound | Select-Object DisplayName, Enabled, Action",
         "Get-NetFirewallRule -Direction Outbound | Where-Object {$_.Action -eq 'Block'}",
         "firewall,outbound,salida"),
        
        ("New-NetFirewallRule", "Red - Firewall", "Crear nueva regla firewall",
         "New-NetFirewallRule -DisplayName 'NOMBRE' -Direction Inbound -LocalPort PUERTO -Protocol TCP -Action Allow",
         "New-NetFirewallRule -DisplayName 'RDP' -Direction Inbound -LocalPort 3389 -Protocol TCP -Action Allow",
         "firewall,crear,regla"),
        
        ("Remove-NetFirewallRule", "Red - Firewall", "Eliminar regla firewall",
         "Remove-NetFirewallRule -DisplayName 'NOMBRE_REGALA'",
         "Remove-NetFirewallRule -DisplayName 'RDP Allow'",
         "firewall,eliminar,borrar"),
        
        ("Enable-NetFirewallRule", "Red - Firewall", "Habilitar regla firewall",
         "Enable-NetFirewallRule -DisplayName 'NOMBRE_REGALA'",
         "Enable-NetFirewallRule -DisplayName 'File and Printer Sharing'",
         "firewall,habilitar,activar"),
        
        ("Disable-NetFirewallRule", "Red - Firewall", "Deshabilitar regla firewall",
         "Disable-NetFirewallRule -DisplayName 'NOMBRE_REGALA'",
         "Disable-NetFirewallRule -DisplayName 'Remote Desktop'",
         "firewall,deshabilitar,desactivar"),
        
        ("Set-NetFirewallRule", "Red - Firewall", "Modificar regla firewall",
         "Set-NetFirewallRule -DisplayName 'NOMBRE' -Enabled True -Action Block",
         "Set-NetFirewallRule -DisplayName 'RDP' -RemoteAddress 192.168.1.0/24",
         "firewall,modificar,cambiar"),
        
        ("Get-NetFirewallProfile", "Red - Firewall", "Ver perfiles firewall",
         "Get-NetFirewallProfile | Select-Object Name, Enabled, DefaultInboundAction, DefaultOutboundAction",
         "Get-NetFirewallProfile | Where-Object {$_.Enabled -eq $true}",
         "firewall,perfiles,domain,public"),
        
        ("Set-NetFirewallProfile", "Red - Firewall", "Configurar perfil firewall",
         "Set-NetFirewallProfile -Name Profile -Enabled True -DefaultInboundAction Block",
         "Set-NetFirewallProfile -Name Public -Enabled True -DefaultInboundAction Block",
         "firewall,perfil,configurar"),
        
        ("Get-NetFirewallInterfaceFilter", "Red - Firewall", "Ver interfaces en reglas",
         "Get-NetFirewallInterfaceFilter | Select-Object InterfaceAlias, Direction",
         "Get-NetFirewallInterfaceFilter | Where-Object {$_.InterfaceAlias -ne 'Any'}",
         "firewall,interfaces,reglas"),
        
        ("Get-NetFirewallServiceFilter", "Red - Firewall", "Ver servicios en reglas",
         "Get-NetFirewallServiceFilter | Select-Object Service, Direction",
         "Get-NetFirewallServiceFilter | Where-Object {$_.Service -ne 'Any'}",
         "firewall,servicios,reglas"),
        
        ("netsh advfirewall", "Red - Firewall", "Firewall desde CMD",
         "netsh advfirewall show allprofiles",
         "netsh advfirewall firewall show rule name=all",
         "firewall,netsh,cmd"),
        
        ("netsh firewall add", "Red - Firewall", "Agregar regla desde CMD",
         "netsh advfirewall firewall add rule name='NOMBRE' dir=in action=allow protocol=TCP localport=PUERTO",
         "netsh advfirewall firewall add rule name='Web' dir=in action=allow protocol=TCP localport=80",
         "firewall,netsh,agregar"),
        
        ("netsh firewall delete", "Red - Firewall", "Eliminar regla desde CMD",
         "netsh advfirewall firewall delete rule name='NOMBRE'",
         "netsh advfirewall firewall delete rule name='Web Server'",
         "firewall,netsh,eliminar"),
        
        ("Get-NetFirewallSecurityFilter", "Red - Firewall", "Ver filtros de seguridad",
         "Get-NetFirewallSecurityFilter | Select-Object Authentication, Encryption, OverrideBlockRules",
         "Get-NetFirewallSecurityFilter | Where-Object {$_.Authentication -ne 'NotRequired'}",
         "firewall,seguridad,autenticacion"),
        
        # RED - WIFI
        ("Get-NetAdapter -Physical", "Red - WiFi", "Ver adaptadores físicos",
         "Get-NetAdapter -Physical | Select-Object Name, InterfaceDescription, Status, LinkSpeed",
         "Get-NetAdapter -Physical | Where-Object {$_.InterfaceDescription -like '*Wireless*'}",
         "wifi,adaptadores,wireless"),
        
        ("netsh wlan show interfaces", "Red - WiFi", "Ver interfaces WiFi",
         "netsh wlan show interfaces",
         "netsh wlan show interfaces | Select-String 'SSID'",
         "wifi,interfaces,netsh"),
        
        ("netsh wlan show networks", "Red - WiFi", "Ver redes WiFi disponibles",
         "netsh wlan show networks",
         "netsh wlan show networks mode=bssid",
         "wifi,redes,disponibles"),
        
        ("netsh wlan show profile", "Red - WiFi", "Ver perfiles WiFi guardados",
         "netsh wlan show profiles",
         "netsh wlan show profile name='NOMBRE_RED'",
         "wifi,perfiles,guardados"),
        
        ("netsh wlan show profile key", "Red - WiFi", "Ver contraseña WiFi",
         "netsh wlan show profile name='NOMBRE_RED' key=clear",
         "netsh wlan show profile name='Empresa' key=clear | Select-String 'Key Content'",
         "wifi,password,contraseña,clave"),
        
        ("netsh wlan connect", "Red - WiFi", "Conectar a red WiFi",
         "netsh wlan connect name='NOMBRE_PERFIL'",
         "netsh wlan connect name='Empresa' ssid='Empresa'",
         "wifi,conectar,ssid"),
        
        ("netsh wlan disconnect", "Red - WiFi", "Desconectar de WiFi",
         "netsh wlan disconnect",
         "netsh wlan disconnect interface='WiFi'",
         "wifi,desconectar"),
        
        ("netsh wlan delete profile", "Red - WiFi", "Eliminar perfil WiFi",
         "netsh wlan delete profile name='NOMBRE_PERFIL'",
         "netsh wlan delete profile name='Red_Vieja'",
         "wifi,eliminar,perfil"),
        
        ("netsh wlan export profile", "Red - WiFi", "Exportar perfil WiFi",
         "netsh wlan export profile name='NOMBRE' folder='RUTA' key=clear",
         "netsh wlan export profile name='Empresa' folder='C:\\Temp' key=clear",
         "wifi,exportar,backup"),
        
        ("netsh wlan import profile", "Red - WiFi", "Importar perfil WiFi",
         "netsh wlan add profile filename='RUTA\\perfil.xml'",
         "netsh wlan add profile filename='C:\\Temp\\Empresa.xml'",
         "wifi,importar,restaurar"),
        
        ("netsh wlan start hostednetwork", "Red - WiFi", "Iniciar hotspot (WiFi virtual)",
         "netsh wlan start hostednetwork",
         "netsh wlan set hostednetwork mode=allow ssid='MiHotspot' key='Password123'",
         "wifi,hotspot,virtual"),
        
        ("netsh wlan stop hostednetwork", "Red - WiFi", "Detener hotspot",
         "netsh wlan stop hostednetwork",
         "netsh wlan stop hostednetwork",
         "wifi,hotspot,detener"),
        
        ("Get-NetConnectionProfile", "Red - WiFi", "Ver perfiles de conexión",
         "Get-NetConnectionProfile | Select-Object Name, InterfaceAlias, NetworkCategory, IPv4Connectivity",
         "Get-NetConnectionProfile | Where-Object {$_.NetworkCategory -eq 'Public'}",
         "wifi,perfiles,conexion,red"),
        
        ("Set-NetConnectionProfile", "Red - WiFi", "Cambiar categoría de red",
         "Set-NetConnectionProfile -Name 'NOMBRE' -NetworkCategory Private",
         "Set-NetConnectionProfile -InterfaceAlias 'WiFi' -NetworkCategory Private",
         "wifi,perfil,privada,publica"),
        
        ("Get-NetAdapterPowerManagement", "Red - WiFi", "Ver configuración energía WiFi",
         "Get-NetAdapterPowerManagement -Name 'WiFi' | Select-Object AllowComputerToTurnOffDevice",
         "Get-NetAdapterPowerManagement -Name '*Wireless*'",
         "wifi,energia,power,ahorro"),
        
        ("Set-NetAdapterPowerManagement", "Red - WiFi", "Configurar energía WiFi",
         "Set-NetAdapterPowerManagement -Name 'WiFi' -AllowComputerToTurnOffDevice Disabled",
         "Set-NetAdapterPowerManagement -Name '*Wireless*' -AllowComputerToTurnOffDevice Disabled",
         "wifi,energia,power,configurar"),
        
        # RED - VPN
        ("Get-VpnConnection", "Red - VPN", "Ver conexiones VPN configuradas",
         "Get-VpnConnection | Select-Object Name, ServerAddress, ConnectionStatus, TunnelType",
         "Get-VpnConnection | Where-Object {$_.ConnectionStatus -eq 'Connected'}",
         "vpn,conexiones,configuradas"),
        
        ("Add-VpnConnection", "Red - VPN", "Crear nueva conexión VPN",
         "Add-VpnConnection -Name 'NOMBRE' -ServerAddress 'SERVER' -TunnelType Pptp -EncryptionLevel Required",
         "Add-VpnConnection -Name 'Empresa' -ServerAddress 'vpn.empresa.com' -TunnelType L2tpIpsec",
         "vpn,crear,nueva"),
        
        ("Remove-VpnConnection", "Red - VPN", "Eliminar conexión VPN",
         "Remove-VpnConnection -Name 'NOMBRE_VPN'",
         "Remove-VpnConnection -Name 'VPN_Vieja' -Force",
         "vpn,eliminar,borrar"),
        
        ("Set-VpnConnection", "Red - VPN", "Modificar conexión VPN",
         "Set-VpnConnection -Name 'NOMBRE' -SplitTunnel $true",
         "Set-VpnConnection -Name 'Empresa' -SplitTunnel $true -EncryptionLevel AES256",
         "vpn,modificar,cambiar"),
        
        ("Connect-VpnConnection", "Red - VPN", "Conectar VPN",
         "Connect-VpnConnection -Name 'NOMBRE_VPN'",
         "Connect-VpnConnection -Name 'Empresa' -Verbose",
         "vpn,conectar"),
        
        ("Disconnect-VpnConnection", "Red - VPN", "Desconectar VPN",
         "Disconnect-VpnConnection -Name 'NOMBRE_VPN'",
         "Disconnect-VpnConnection -Name 'Empresa'",
         "vpn,desconectar"),
        
        ("Get-VpnConnectionProxy", "Red - VPN", "Ver proxy de VPN",
         "Get-VpnConnectionProxy -VpnConnection 'NOMBRE'",
         "Get-VpnConnectionProxy -VpnConnection 'Empresa'",
         "vpn,proxy,configuracion"),
        
        ("Set-VpnConnectionProxy", "Red - VPN", "Configurar proxy VPN",
         "Set-VpnConnectionProxy -VpnConnection 'NOMBRE' -ProxyServer 'PROXY:PUERTO'",
         "Set-VpnConnectionProxy -VpnConnection 'Empresa' -ProxyServer 'proxy.empresa.com:8080'",
         "vpn,proxy,configurar"),
        
        ("Get-NetIPsecRule", "Red - VPN", "Ver reglas IPsec",
         "Get-NetIPsecRule | Select-Object DisplayName, Enabled, Direction, Action",
         "Get-NetIPsecRule | Where-Object {$_.Enabled -eq $true}",
         "vpn,ipsec,reglas,seguridad"),
        
        ("Get-NetIPsecMainModeSA", "Red - VPN", "Ver asociaciones de seguridad IPsec",
         "Get-NetIPsecMainModeSA | Select-Object LocalAddress, RemoteAddress, EncryptionMethod",
         "Get-NetIPsecMainModeSA | Where-Object {$_.RemoteAddress -ne '::'}",
         "vpn,ipsec,sa,seguridad"),
        
        ("Get-NetIPsecQuickModeSA", "Red - VPN", "Ver SA modo rápido IPsec",
         "Get-NetIPsecQuickModeSA | Select-Object LocalAddress, RemoteAddress, FirstTransform",
         "Get-NetIPsecQuickModeSA",
         "vpn,ipsec,quickmode,sa"),
        
        ("Remove-NetIPsecSA", "Red - VPN", "Eliminar SA IPsec",
         "Remove-NetIPsecMainModeSA -RemoteAddress IP",
         "Remove-NetIPsecMainModeSA -RemoteAddress 203.0.113.50",
         "vpn,ipsec,eliminar,reset"),
        
        ("Test-NetConnection -IPsec", "Red - VPN", "Test de conectividad IPsec",
         "Test-NetConnection -ComputerName REMOTE -Port 500 -InformationLevel Detailed",
         "Test-NetConnection -ComputerName vpn.empresa.com -Port 500",
         "vpn,ipsec,test,puerto"),
        
        ("rasphone", "Red - VPN", "Gestor de conexiones RAS (VPN/Dial-up)",
         "rasphone",
         "rasphone -d 'NOMBRE_VPN'",
         "vpn,ras,dialup,clasico"),
        
        # RED - SNMP
        ("Get-SnmpCommunity", "Red - SNMP", "Ver comunidades SNMP (si módulo instalado)",
         "Get-SnmpCommunity | Select-Object CommunityString, SecurityName",
         "Get-SnmpCommunity",
         "snmp,comunidades,seguridad"),
        
        ("Set-SnmpCommunity", "Red - SNMP", "Configurar comunidad SNMP",
         "Set-SnmpCommunity -CommunityString 'public' -SecurityName 'snmpuser'",
         "Set-SnmpCommunity -CommunityString 'nueva_comunidad' -SecurityName 'admin'",
         "snmp,comunidad,configurar"),
        
        ("Get-SnmpTarget", "Red - SNMP", "Ver targets SNMP configurados",
         "Get-SnmpTarget | Select-Object TargetName, Address, Port",
         "Get-SnmpTarget | Where-Object {$_.Port -eq 161}",
         "snmp,targets,destinos"),
        
        ("Add-SnmpTarget", "Red - SNMP", "Agregar target SNMP",
         "Add-SnmpTarget -TargetName 'NOMBRE' -Address 'IP' -Port 161",
         "Add-SnmpTarget -TargetName 'Switch1' -Address '192.168.1.10' -Port 161",
         "snmp,target,agregar"),
        
        ("Remove-SnmpTarget", "Red - SNMP", "Eliminar target SNMP",
         "Remove-SnmpTarget -TargetName 'NOMBRE'",
         "Remove-SnmpTarget -TargetName 'Switch_Viejo'",
         "snmp,target,eliminar"),
        
        ("Get-SnmpAgent", "Red - SNMP", "Ver configuración agente SNMP",
         "Get-SnmpAgent | Select-Object Contact, Location, Service",
         "Get-SnmpAgent",
         "snmp,agente,configuracion"),
        
        ("Set-SnmpAgent", "Red - SNMP", "Configurar agente SNMP",
         "Set-SnmpAgent -Contact 'ADMIN' -Location 'SERVER_ROOM'",
         "Set-SnmpAgent -Contact 'IT Dept' -Location 'Piso 3'",
         "snmp,agente,configurar"),
        
        ("snmpwalk", "Red - SNMP", "SNMP walk desde CMD (si instalado)",
         "snmpwalk -v2c -c COMMUNITY IP",
         "snmpwalk -v2c -c public 192.168.1.1",
         "snmp,walk,consulta"),
        
        ("snmpget", "Red - SNMP", "SNMP get desde CMD",
         "snmpget -v2c -c COMMUNITY IP OID",
         "snmpget -v2c -c public 192.168.1.1 .1.3.6.1.2.1.1.1.0",
         "snmp,get,oid"),
        
        ("Test-SNMP", "Red - SNMP", "Test de conectividad SNMP",
         "Test-NetConnection -ComputerName IP -Port 161",
         "Test-NetConnection -ComputerName 192.168.1.1 -Port 161",
         "snmp,test,puerto,conectividad"),
        
        # RED - RUTAS AVANZADAS
        ("Get-NetRoute -Detailed", "Red - Rutas", "Ver tabla de rutas completa",
         "Get-NetRoute -AddressFamily IPv4 | Select-Object DestinationPrefix, NextHop, InterfaceAlias, RouteMetric",
         "Get-NetRoute | Sort-Object RouteMetric",
         "rutas,tabla,ipv4"),
        
        ("Get-NetRoute -Blackhole", "Red - Rutas", "Ver rutas blackhole",
         "Get-NetRoute | Where-Object {$_.Type -eq 'Blackhole'}",
         "Get-NetRoute | Where-Object {$_.Type -eq 'Drop'}",
         "rutas,blackhole,drop"),
        
        ("New-NetRoute", "Red - Rutas", "Agregar ruta estática",
         "New-NetRoute -DestinationPrefix 'RED/MASK' -NextHop 'GATEWAY' -InterfaceAlias 'NOMBRE'",
         "New-NetRoute -DestinationPrefix '10.0.0.0/8' -NextHop '192.168.1.1' -InterfaceAlias 'Ethernet'",
         "rutas,agregar,estatica"),
        
        ("Remove-NetRoute", "Red - Rutas", "Eliminar ruta estática",
         "Remove-NetRoute -DestinationPrefix 'RED/MASK' -NextHop 'GATEWAY'",
         "Remove-NetRoute -DestinationPrefix '10.0.0.0/8' -NextHop '192.168.1.1'",
         "rutas,eliminar,borrar"),
        
        ("Set-NetRoute", "Red - Rutas", "Modificar ruta existente",
         "Set-NetRoute -DestinationPrefix 'RED/MASK' -NextHop 'NUEVO_GATEWAY'",
         "Set-NetRoute -DestinationPrefix '0.0.0.0/0' -NextHop '192.168.1.254'",
         "rutas,modificar,cambiar"),
        
        ("route print", "Red - Rutas", "Ver rutas desde CMD",
         "route print",
         "route print -4",
         "rutas,cmd,print"),
        
        ("route add", "Red - Rutas", "Agregar ruta desde CMD",
         "route add RED mask MASK GATEWAY",
         "route add 10.0.0.0 mask 255.0.0.0 192.168.1.1",
         "rutas,agregar,cmd"),
        
        ("route add -p", "Red - Rutas", "Agregar ruta persistente (CMD)",
         "route -p add RED mask MASK GATEWAY",
         "route -p add 10.0.0.0 mask 255.0.0.0 192.168.1.1",
         "rutas,persistente,cmd"),
        
        ("route delete", "Red - Rutas", "Eliminar ruta desde CMD",
         "route delete RED",
         "route delete 10.0.0.0",
         "rutas,eliminar,cmd"),
        
        ("route change", "Red - Rutas", "Cambiar ruta desde CMD",
         "route change RED mask MASK NUEVO_GATEWAY",
         "route change 10.0.0.0 mask 255.0.0.0 192.168.1.254",
         "rutas,cambiar,cmd"),
        
        ("Get-NetIPConfiguration -Detailed", "Red - Rutas", "Configuración IP detallada",
         "Get-NetIPConfiguration -Detailed | Select-Object InterfaceAlias, IPv4Address, IPv4DefaultGateway, DNSServer",
         "Get-NetIPConfiguration -Detailed",
         "ip,configuracion,detalles"),
        
        ("Get-NetIPAddress -Detailed", "Red - Rutas", "Ver IPs con detalles",
         "Get-NetIPAddress | Select-Object InterfaceAlias, IPAddress, PrefixLength, AddressFamily, AddressState",
         "Get-NetIPAddress | Where-Object {$_.AddressState -eq 'Preferred'}",
         "ip,direcciones,estado"),
        
        ("New-NetIPAddress", "Red - Rutas", "Configurar IP estática",
         "New-NetIPAddress -IPAddress 'IP' -PrefixLength MASK -DefaultGateway 'GW' -InterfaceAlias 'NOMBRE'",
         "New-NetIPAddress -IPAddress '192.168.1.100' -PrefixLength 24 -DefaultGateway '192.168.1.1' -InterfaceAlias 'Ethernet'",
         "ip,estatica,configurar"),
        
        ("Remove-NetIPAddress", "Red - Rutas", "Eliminar IP configurada",
         "Remove-NetIPAddress -IPAddress 'IP' -InterfaceAlias 'NOMBRE'",
         "Remove-NetIPAddress -IPAddress '192.168.1.100' -InterfaceAlias 'Ethernet'",
         "ip,eliminar,borrar"),
        
        ("Set-DnsClientServerAddress", "Red - Rutas", "Configurar DNS por interfaz",
         "Set-DnsClientServerAddress -InterfaceAlias 'NOMBRE' -ServerAddresses 'DNS1','DNS2'",
         "Set-DnsClientServerAddress -InterfaceAlias 'Ethernet' -ServerAddresses '8.8.8.8','8.8.4.4'",
         "dns,configurar,interfaz"),
        
        # RED - DIAGNÓSTICO AVANZADO
        ("Get-NetAdapterStatistics", "Red - Diagnóstico", "Estadísticas de adaptador",
         "Get-NetAdapterStatistics | Select-Object Name, ReceivedBytes, SentBytes, ReceivedErrors, SentErrors",
         "Get-NetAdapterStatistics | Where-Object {$_.ReceivedErrors -gt 0}",
         "red,estadisticas,errores"),
        
        ("Get-NetAdapterHardwareInfo", "Red - Diagnóstico", "Info hardware de adaptador",
         "Get-NetAdapterHardwareInfo | Select-Object Name, Manufacturer, DriverVersion, BusType",
         "Get-NetAdapterHardwareInfo",
         "red,hardware,driver"),
        
        ("Get-NetAdapterAdvancedProperty", "Red - Diagnóstico", "Ver propiedades avanzadas",
         "Get-NetAdapterAdvancedProperty -Name 'Ethernet' | Select-Object DisplayName, DisplayValue",
         "Get-NetAdapterAdvancedProperty -Name '*Wireless*'",
         "red,propiedades,avanzado"),
        
        ("Set-NetAdapterAdvancedProperty", "Red - Diagnóstico", "Configurar propiedad avanzada",
         "Set-NetAdapterAdvancedProperty -Name 'Ethernet' -DisplayName 'PROP' -DisplayValue 'VALOR'",
         "Set-NetAdapterAdvancedProperty -Name 'Ethernet' -DisplayName 'Speed & Duplex' -DisplayValue '1.0 Gbps Full Duplex'",
         "red,configurar,propiedades"),
        
        ("Reset-NetAdapterAdvancedProperty", "Red - Diagnóstico", "Resetear propiedad a default",
         "Reset-NetAdapterAdvancedProperty -Name 'Ethernet' -DisplayName 'PROP'",
         "Reset-NetAdapterAdvancedProperty -Name 'Ethernet' -DisplayName 'Speed & Duplex'",
         "red,reset,default"),
        
        ("Get-NetAdapterRss", "Red - Diagnóstico", "Ver configuración RSS",
         "Get-NetAdapterRss -Name 'Ethernet' | Select-Object Enabled, NumberOfReceiveQueues",
         "Get-NetAdapterRss",
         "red,rss,queues"),
        
        ("Set-NetAdapterRss", "Red - Diagnóstico", "Configurar RSS",
         "Set-NetAdapterRss -Name 'Ethernet' -Enabled $true -NumberOfReceiveQueues 4",
         "Set-NetAdapterRss -Name 'Ethernet' -Enabled $true",
         "red,rss,configurar"),
        
        ("Get-NetAdapterChecksumOffload", "Red - Diagnóstico", "Ver checksum offload",
         "Get-NetAdapterChecksumOffload -Name 'Ethernet'",
         "Get-NetAdapterChecksumOffload",
         "red,checksum,offload"),
        
        ("Set-NetAdapterChecksumOffload", "Red - Diagnóstico", "Configurar checksum offload",
         "Set-NetAdapterChecksumOffload -Name 'Ethernet' -TcpIPv4 RxEnabled TxEnabled",
         "Set-NetAdapterChecksumOffload -Name 'Ethernet' -TcpIPv4 RxEnabled TxEnabled -UdpIPv4 RxEnabled TxEnabled",
         "red,checksum,configurar"),
        
        ("Get-NetAdapterLso", "Red - Diagnóstico", "Ver Large Send Offload",
         "Get-NetAdapterLso -Name 'Ethernet'",
         "Get-NetAdapterLso",
         "red,lso,offload"),
        
        ("Set-NetAdapterLso", "Red - Diagnóstico", "Configurar LSO",
         "Set-NetAdapterLso -Name 'Ethernet' -Enabled $false",
         "Set-NetAdapterLso -Name 'Ethernet' -Enabled $true",
         "red,lso,configurar"),
        
        ("Get-NetAdapterVmQ", "Red - Diagnóstico", "Ver VMQ configuration",
         "Get-NetAdapterVmQ -Name 'Ethernet'",
         "Get-NetAdapterVmQ",
         "red,vmq,virtualizacion"),
        
        ("Disable-NetAdapter", "Red - Diagnóstico", "Deshabilitar adaptador",
         "Disable-NetAdapter -Name 'Ethernet' -Confirm:$false",
         "Disable-NetAdapter -Name 'Ethernet' -Confirm:$false",
         "red,deshabilitar,disable"),
        
        ("Enable-NetAdapter", "Red - Diagnóstico", "Habilitar adaptador",
         "Enable-NetAdapter -Name 'Ethernet'",
         "Enable-NetAdapter -Name 'Ethernet'",
         "red,habilitar,enable"),
        
        ("Restart-NetAdapter", "Red - Diagnóstico", "Reiniciar adaptador",
         "Restart-NetAdapter -Name 'Ethernet'",
         "Restart-NetAdapter -Name 'Ethernet'",
         "red,reiniciar,restart"),
        
        ("Reset-NetAdapter", "Red - Diagnóstico", "Resetear adaptador",
         "Reset-NetAdapter -Name 'Ethernet'",
         "Reset-NetAdapter -Name 'Ethernet'",
         "red,resetear,reset"),
        
        ("Get-NetAdapterBinding", "Red - Diagnóstico", "Ver bindings de adaptador",
         "Get-NetAdapterBinding -Name 'Ethernet' | Select-Object ComponentID, Enabled",
         "Get-NetAdapterBinding -Name 'Ethernet' | Where-Object {$_.Enabled -eq $true}",
         "red,bindings,componentes"),
        
        ("Set-NetAdapterBinding", "Red - Diagnóstico", "Configurar bindings",
         "Set-NetAdapterBinding -Name 'Ethernet' -ComponentID ms_tcpip -Enabled $true",
         "Set-NetAdapterBinding -Name 'Ethernet' -ComponentID ms_lltdio -Enabled $false",
         "red,bindings,configurar"),
        
        ("Get-NetAdapterSriov", "Red - Diagnóstico", "Ver configuración SR-IOV",
         "Get-NetAdapterSriov -Name 'Ethernet'",
         "Get-NetAdapterSriov",
         "red,sriov,virtualizacion"),
        
        ("Get-NetAdapterDataPathConfiguration", "Red - Diagnóstico", "Ver configuración datapath",
         "Get-NetAdapterDataPathConfiguration -Name 'Ethernet'",
         "Get-NetAdapterDataPathConfiguration",
         "red,datapath,configuracion"),
        
        ("Get-NetAdapterQos", "Red - Diagnóstico", "Ver configuración QoS",
         "Get-NetAdapterQos -Name 'Ethernet'",
         "Get-NetAdapterQos",
         "red,qos,calidad"),
        
        ("Get-NetAdapterRsc", "Red - Diagnóstico", "Ver Receive Segment Coalescing",
         "Get-NetAdapterRsc -Name 'Ethernet'",
         "Get-NetAdapterRsc",
         "red,rsc,coalescing"),
        
        ("Get-NetAdapterEncapsulatedPacketTaskOffload", "Red - Diagnóstico", "Ver offload de paquetes",
         "Get-NetAdapterEncapsulatedPacketTaskOffload -Name 'Ethernet'",
         "Get-NetAdapterEncapsulatedPacketTaskOffload",
         "red,offload,paquetes"),
        
        # RED - MONITOREO
        ("Get-Counter", "Red - Monitoreo", "Ver counters de rendimiento",
         "Get-Counter '\\Network Interface(*)\\Bytes Total/sec'",
         "Get-Counter '\\Network Interface(*)\\Bytes Total/sec' -SampleInterval 2 -MaxSamples 5",
         "red,monitoreo,counters"),
        
        ("Get-Counter -Network", "Red - Monitoreo", "Múltiples counters de red",
         "Get-Counter '\\Network Interface(*)\\Bytes Total/sec', '\\Network Interface(*)\\Packets/sec', '\\Network Interface(*)\\Output Queue Length'",
         "Get-Counter -Counter '\\Network Interface(*)\\*' -ListSet",
         "red,monitoreo,multiple"),
        
        ("Get-NetAdapter | Select", "Red - Monitoreo", "Ver estado rápido de adaptadores",
         "Get-NetAdapter | Select-Object Name, Status, LinkSpeed, MediaType",
         "Get-NetAdapter | Where-Object {$_.Status -eq 'Up'} | Select-Object Name, LinkSpeed",
         "red,estado,rapido"),
        
        ("Get-NetAdapter | fl", "Red - Monitoreo", "Ver detalles completos de adaptadores",
         "Get-NetAdapter | Format-List *",
         "Get-NetAdapter -Name 'Ethernet' | Format-List *",
         "red,detalles,completo"),
        
        ("Get-NetIPConfiguration", "Red - Monitoreo", "Resumen configuración IP",
         "Get-NetIPConfiguration | Select-Object InterfaceAlias, IPv4Address, IPv4DefaultGateway",
         "Get-NetIPConfiguration | Where-Object {$_.IPv4DefaultGateway -ne $null}",
         "red,ip,resumen"),
        
        ("Get-NetProfile", "Red - Monitoreo", "Ver perfiles de red",
         "Get-NetConnectionProfile | Select-Object Name, NetworkCategory, IPv4Connectivity",
         "Get-NetConnectionProfile",
         "red,perfiles,estado"),
        
        ("Test-Connection -Mtu", "Red - Monitoreo", "Test de MTU",
         "Test-Connection -ComputerName DESTINO -Size MTU -DontFragment",
         "Test-Connection -ComputerName 8.8.8.8 -Size 1472 -DontFragment",
         "red,mtu,test"),
        
        ("Get-NetAdapterMtu", "Red - Monitoreo", "Ver MTU de adaptadores",
         "Get-NetAdapter | Select-Object Name, MTU",
         "Get-NetAdapter -Name 'Ethernet' | Select-Object MTU",
         "red,mtu,ver"),
        
        ("Set-NetAdapterMtu", "Red - Monitoreo", "Configurar MTU",
         "Set-NetAdapterMtu -Name 'Ethernet' -Mtu 1500",
         "Set-NetAdapterMtu -Name 'Ethernet' -Mtu 9000",
         "red,mtu,configurar,jumbo"),
        
        ("Get-NetAdapterVmqQueue", "Red - Monitoreo", "Ver colas VMQ",
         "Get-NetAdapterVmqQueue -Name 'Ethernet'",
         "Get-NetAdapterVmqQueue",
         "red,vmq,colas"),
        
        ("Get-NetAdapterPacketDirect", "Red - Monitoreo", "Ver configuración PacketDirect",
         "Get-NetAdapterPacketDirect -Name 'Ethernet'",
         "Get-NetAdapterPacketDirect",
         "red,packetdirect,rendimiento"),
        
        ("Get-NetAdapterPowerManagement", "Red - Monitoreo", "Ver power management",
         "Get-NetAdapterPowerManagement -Name 'Ethernet' | Select-Object AllowComputerToTurnOffDevice, WakeOnMagicPacket",
         "Get-NetAdapterPowerManagement",
         "red,power,energia"),
        
        ("Get-NetAdapterWol", "Red - Monitoreo", "Ver configuración Wake-on-LAN",
         "Get-NetAdapterWol -Name 'Ethernet'",
         "Get-NetAdapterWol",
         "red,wol,wakeonlan"),
        
        ("Enable-NetAdapterWol", "Red - Monitoreo", "Habilitar Wake-on-LAN",
         "Enable-NetAdapterWol -Name 'Ethernet'",
         "Enable-NetAdapterWol -Name 'Ethernet' -WakeOnMagicPacket $true",
         "red,wol,habilitar"),
        
        ("Disable-NetAdapterWol", "Red - Monitoreo", "Deshabilitar Wake-on-LAN",
         "Disable-NetAdapterWol -Name 'Ethernet'",
         "Disable-NetAdapterWol -Name 'Ethernet'",
         "red,wol,deshabilitar"),
        
        # RED - TROUBLESHOOTING
        ("Get-NetEventNetworkAdapter", "Red - Troubleshooting", "Ver adaptadores para captura",
         "Get-NetEventNetworkAdapter | Select-Object Name, PromiscuousMode",
         "Get-NetEventNetworkAdapter",
         "red,captura,adaptadores"),
        
        ("New-NetEventSession", "Red - Troubleshooting", "Crear sesión de captura",
         "New-NetEventSession -Name 'CAPTURE' -LocalPath 'C:\\Temp\\capture.etl'",
         "New-NetEventSession -Name 'CAPTURE' -CaptureMode SaveToFile -LocalPath 'C:\\Temp\\capture.etl'",
         "red,captura,sesion"),
        
        ("Add-NetEventNetworkAdapter", "Red - Troubleshooting", "Agregar adaptador a captura",
         "Add-NetEventNetworkAdapter -Name 'Ethernet' -SessionName 'CAPTURE'",
         "Add-NetEventNetworkAdapter -Name 'Ethernet'",
         "red,captura,adaptador"),
        
        ("Start-NetEventSession", "Red - Troubleshooting", "Iniciar captura",
         "Start-NetEventSession -Name 'CAPTURE'",
         "Start-NetEventSession -Name 'CAPTURE'",
         "red,captura,iniciar"),
        
        ("Stop-NetEventSession", "Red - Troubleshooting", "Detener captura",
         "Stop-NetEventSession -Name 'CAPTURE'",
         "Stop-NetEventSession -Name 'CAPTURE'",
         "red,captura,detener"),
        
        ("Remove-NetEventSession", "Red - Troubleshooting", "Eliminar sesión de captura",
         "Remove-NetEventSession -Name 'CAPTURE'",
         "Remove-NetEventSession -Name 'CAPTURE'",
         "red,captura,eliminar"),
        
        ("Get-NetEventSession", "Red - Troubleshooting", "Ver sesiones de captura",
         "Get-NetEventSession | Select-Object Name, Status, LocalPath",
         "Get-NetEventSession",
         "red,captura,sesiones"),
        
        ("netsh trace start", "Red - Troubleshooting", "Iniciar trace de red (CMD)",
         "netsh trace start capture=yes tracefile=C:\\Temp\\trace.etl",
         "netsh trace start capture=yes persistent=yes",
         "red,trace,captura"),
        
        ("netsh trace stop", "Red - Troubleshooting", "Detener trace de red",
         "netsh trace stop",
         "netsh trace stop",
         "red,trace,detener"),
        
        ("netsh trace show", "Red - Troubleshooting", "Ver estado del trace",
         "netsh trace show status",
         "netsh trace show status",
         "red,trace,estado"),
        
        ("Get-NetAdapterNetworkTroubleshooting", "Red - Troubleshooting", "Diagnóstico de adaptador",
         "Get-NetAdapter | Where-Object {$_.Status -ne 'Up'} | Select-Object Name, Status, InterfaceDescription",
         "Get-NetAdapter | Where-Object {$_.Status -eq 'Disconnected'}",
         "red,troubleshooting,diagnostico"),
        
        ("Test-NetConnection -Common", "Red - Troubleshooting", "Test rápido de conectividad",
         "Test-NetConnection -CommonTCPPort HTTP -ComputerName DESTINO",
         "Test-NetConnection -CommonTCPPort HTTPS -ComputerName google.com",
         "red,test,rapido"),
        
        ("Get-NetAdapter | test", "Red - Troubleshooting", "Test de velocidad de link",
         "Get-NetAdapter | Select-Object Name, LinkSpeed, MediaConnectState",
         "Get-NetAdapter | Where-Object {$_.LinkSpeed -lt 1Gbps}",
         "red,velocidad,link"),
        
        ("Get-NetAdapter | errors", "Red - Troubleshooting", "Ver errores de adaptador",
         "Get-NetAdapterStatistics | Where-Object {$_.ReceivedErrors -gt 0 -or $_.SentErrors -gt 0}",
         "Get-NetAdapterStatistics | Select-Object Name, ReceivedErrors, SentErrors",
         "red,errores,estadisticas"),
        
        ("Clear-NetAdapterStatistics", "Red - Troubleshooting", "Resetear estadísticas",
         "Clear-NetAdapterStatistics -Name 'Ethernet'",
         "Clear-NetAdapterStatistics -Name 'Ethernet'",
         "red,estadisticas,reset"),
        
        ("Get-NetAdapterReceiveScaling", "Red - Troubleshooting", "Ver Receive Scaling",
         "Get-NetAdapterReceiveScaling -Name 'Ethernet'",
         "Get-NetAdapterReceiveScaling",
         "red,receive,scaling"),
        
        ("Get-NetAdapterInterruptModeration", "Red - Troubleshooting", "Ver interrupt moderation",
         "Get-NetAdapterInterruptModeration -Name 'Ethernet'",
         "Get-NetAdapterInterruptModeration",
         "red,interrupt,moderation"),
        
        ("Get-NetAdapterFlowControl", "Red - Troubleshooting", "Ver flow control",
         "Get-NetAdapterFlowControl -Name 'Ethernet'",
         "Get-NetAdapterFlowControl",
         "red,flow,control"),
        
        ("Get-NetAdapterEnergySaver", "Red - Troubleshooting", "Ver energy saver",
         "Get-NetAdapterEnergySaver -Name 'Ethernet'",
         "Get-NetAdapterEnergySaver",
         "red,energia,ahorro"),
        
        ("Get-NetAdapterAdvancedSetting", "Red - Troubleshooting", "Ver settings avanzados",
         "Get-NetAdapterAdvancedProperty -Name 'Ethernet' | Select-Object DisplayName, DisplayValue, RegistryKeyword",
         "Get-NetAdapterAdvancedProperty -Name 'Ethernet'",
         "red,settings,avanzados"),
        
        ("Get-NetAdapterDriver", "Red - Troubleshooting", "Ver información del driver",
         "Get-NetAdapter | Get-NetAdapterDriver | Select-Object Name, DriverVersion, DriverDate",
         "Get-NetAdapterDriver -Name 'Ethernet'",
         "red,driver,version"),
        
        ("Update-NetAdapterDriver", "Red - Troubleshooting", "Actualizar driver",
         "Update-NetAdapterDriver -Name 'Ethernet'",
         "Update-NetAdapterDriver -Name 'Ethernet' -InfPath 'C:\\Drivers\\net.inf'",
         "red,driver,actualizar"),
        
        ("Get-WinEvent -Network", "Red - Troubleshooting", "Ver logs de eventos de red",
         "Get-WinEvent -LogName 'Microsoft-Windows-NetworkProfile/Operational' -MaxEvents 20",
         "Get-WinEvent -LogName 'Microsoft-Windows-TCPIP' -MaxEvents 20",
         "red,logs,eventos"),
        
        ("Get-WinEvent -Filter", "Red - Troubleshooting", "Filtrar eventos de red",
         "Get-WinEvent -FilterHashtable @{LogName='System'; Id=7001,7002,7036} -MaxEvents 50",
         "Get-WinEvent -FilterHashtable @{LogName='System'; Level=2} -MaxEvents 50",
         "red,logs,filtro,errores"),
        
        ("wevtutil", "Red - Troubleshooting", "Gestión de logs desde CMD",
         "wevtutil qe System /q:\"*[System[(EventID=7001)]]\" /c:10 /f:text",
         "wevtutil qe 'Microsoft-Windows-TCPIP' /c:20 /f:text",
         "red,logs,cmd,eventos"),
        
        ("Get-NetAdapter | rename", "Red - Troubleshooting", "Renombrar adaptador",
         "Rename-NetAdapter -Name 'VIEJO' -NewName 'NUEVO'",
         "Rename-NetAdapter -Name 'Ethernet 2' -NewName 'Ethernet'",
         "red,rename,cambiar,nombre"),
        
        ("Get-NetAdapter | mac", "Red - Troubleshooting", "Ver/cambiar MAC address",
         "Get-NetAdapter | Select-Object Name, MacAddress",
         "Set-NetAdapter -Name 'Ethernet' -MacAddress '00-11-22-33-44-55'",
         "red,mac,address"),
        
        ("Get-NetAdapter | vlan", "Red - Troubleshooting", "Ver configuración VLAN",
         "Get-NetAdapter -Name 'Ethernet' | Get-NetAdapterVlan",
         "Get-NetAdapterVlan -Name 'Ethernet'",
         "red,vlan,configuracion"),
        
        ("Set-NetAdapterVlan", "Red - Troubleshooting", "Configurar VLAN",
         "Set-NetAdapterVlan -Name 'Ethernet' -VlanId ID -VlanPriority PRIORITY",
         "Set-NetAdapterVlan -Name 'Ethernet' -VlanId 100",
         "red,vlan,configurar"),
        
        ("Get-NetAdapterTeam", "Red - Troubleshooting", "Ver teams de adaptadores",
         "Get-NetAdapterTeam | Select-Object Name, TeamMembers, TeamingMode",
         "Get-NetAdapterTeam",
         "red,team,nic teaming"),
        
        ("New-NetAdapterTeam", "Red - Troubleshooting", "Crear team de adaptadores",
         "New-NetAdapterTeam -Name 'TEAM' -TeamMembers 'Ethernet1','Ethernet2'",
         "New-NetAdapterTeam -Name 'LAN' -TeamMembers 'Ethernet1','Ethernet2' -TeamingMode SwitchIndependent",
         "red,team,crear"),
        
        ("Remove-NetAdapterTeam", "Red - Troubleshooting", "Eliminar team",
         "Remove-NetAdapterTeam -Name 'TEAM'",
         "Remove-NetAdapterTeam -Name 'LAN'",
         "red,team,eliminar"),
        
        ("Get-NetAdapterTeamMember", "Red - Troubleshooting", "Ver miembros de team",
         "Get-NetAdapterTeamMember -Team 'TEAM' | Select-Object Name, Active, Primary",
         "Get-NetAdapterTeamMember -Team 'LAN'",
         "red,team,miembros"),
        
        ("Add-NetAdapterTeamMember", "Red - Troubleshooting", "Agregar miembro a team",
         "Add-NetAdapterTeamMember -Name 'ADAPTADOR' -Team 'TEAM'",
         "Add-NetAdapterTeamMember -Name 'Ethernet3' -Team 'LAN'",
         "red,team,agregar"),
        
        ("Remove-NetAdapterTeamMember", "Red - Troubleshooting", "Quitar miembro de team",
         "Remove-NetAdapterTeamMember -Name 'ADAPTADOR' -Team 'TEAM'",
         "Remove-NetAdapterTeamMember -Name 'Ethernet2' -Team 'LAN'",
         "red,team,quitar"),
        
        ("Get-NetAdapterTeamStatic", "Red - Troubleshooting", "Ver teams estáticos",
         "Get-NetAdapterTeamStatic",
         "Get-NetAdapterTeamStatic | Select-Object Name, TeamMembers",
         "red,team,estatico"),
        
        ("Get-NetLbfoTeam", "Red - Troubleshooting", "Ver LBFO teams (legacy)",
         "Get-NetLbfoTeam | Select-Object Name, Members, LoadBalancingAlgorithm",
         "Get-NetLbfoTeam",
         "red,lbfo,team,legacy"),
        
        ("Get-NetLbfoTeamMember", "Red - Troubleshooting", "Ver miembros LBFO",
         "Get-NetLbfoTeamMember -Team 'TEAM'",
         "Get-NetLbfoTeamMember",
         "red,lbfo,miembros"),
        
        ("Get-NetLbfoSystemSetting", "Red - Troubleshooting", "Ver configuración LBFO",
         "Get-NetLbfoSystemSetting",
         "Get-NetLbfoSystemSetting | Select-Object *",
         "red,lbfo,configuracion"),
        
        # RED - HYPER-V NETWORKING
        ("Get-VMSwitch", "Red - Hyper-V", "Ver switches virtuales Hyper-V",
         "Get-VMSwitch | Select-Object Name, SwitchType, NetAdapterInterfaceDescription",
         "Get-VMSwitch | Where-Object {$_.SwitchType -eq 'External'}",
         "hyperv,switch,virtual"),
        
        ("New-VMSwitch", "Red - Hyper-V", "Crear switch virtual",
         "New-VMSwitch -Name 'NOMBRE' -NetAdapterName 'ETHERNET' -AllowManagementOS $true",
         "New-VMSwitch -Name 'External' -NetAdapterName 'Ethernet' -AllowManagementOS $true",
         "hyperv,switch,crear"),
        
        ("Remove-VMSwitch", "Red - Hyper-V", "Eliminar switch virtual",
         "Remove-VMSwitch -Name 'NOMBRE'",
         "Remove-VMSwitch -Name 'Switch_Viejo'",
         "hyperv,switch,eliminar"),
        
        ("Set-VMSwitch", "Red - Hyper-V", "Configurar switch virtual",
         "Set-VMSwitch -Name 'NOMBRE' -Notes 'DESCRIPCION'",
         "Set-VMSwitch -Name 'External' -Notes 'Switch para produccion'",
         "hyperv,switch,configurar"),
        
        ("Get-VMNetworkAdapter", "Red - Hyper-V", "Ver adaptadores de VM",
         "Get-VMNetworkAdapter -VMName 'NOMBRE_VM' | Select-Object Name, MacAddress, IPAddresses",
         "Get-VMNetworkAdapter -All | Select-Object VMName, Name, SwitchName",
         "hyperv,vm,adaptador"),
        
        ("Add-VMNetworkAdapter", "Red - Hyper-V", "Agregar adaptador a VM",
         "Add-VMNetworkAdapter -VMName 'NOMBRE_VM' -SwitchName 'SWITCH'",
         "Add-VMNetworkAdapter -VMName 'Web01' -SwitchName 'External'",
         "hyperv,vm,agregar"),
        
        ("Remove-VMNetworkAdapter", "Red - Hyper-V", "Quitar adaptador de VM",
         "Remove-VMNetworkAdapter -VMName 'NOMBRE_VM' -Name 'ADAPTADOR'",
         "Remove-VMNetworkAdapter -VMName 'Web01' -Name 'Network Adapter'",
         "hyperv,vm,quitar"),
        
        ("Set-VMNetworkAdapter", "Red - Hyper-V", "Configurar adaptador VM",
         "Set-VMNetworkAdapter -VMName 'NOMBRE_VM' -MacAddressSpoofing On",
         "Set-VMNetworkAdapter -VMName 'Web01' -MacAddressSpoofing On",
         "hyperv,vm,configurar"),
        
        ("Get-VMNetworkAdapterVlan", "Red - Hyper-V", "Ver VLAN de VM",
         "Get-VMNetworkAdapterVlan -VMName 'NOMBRE_VM'",
         "Get-VMNetworkAdapterVlan -VMName 'Web01'",
         "hyperv,vm,vlan"),
        
        ("Set-VMNetworkAdapterVlan", "Red - Hyper-V", "Configurar VLAN de VM",
         "Set-VMNetworkAdapterVlan -VMName 'NOMBRE_VM' -Access -VlanId ID",
         "Set-VMNetworkAdapterVlan -VMName 'Web01' -Access -VlanId 100",
         "hyperv,vm,vlan,configurar"),
        
        ("Get-VMNetworkAdapterAcl", "Red - Hyper-V", "Ver ACLs de adaptador VM",
         "Get-VMNetworkAdapterAcl -VMName 'NOMBRE_VM'",
         "Get-VMNetworkAdapterAcl -VMName 'Web01'",
         "hyperv,vm,acl,seguridad"),
        
        ("Add-VMNetworkAdapterAcl", "Red - Hyper-V", "Agregar ACL a VM",
         "Add-VMNetworkAdapterAcl -VMName 'NOMBRE_VM' -Direction Inbound -Action Deny -RemoteIPAddress 'IP'",
         "Add-VMNetworkAdapterAcl -VMName 'Web01' -Direction Inbound -Action Deny -RemoteIPAddress '10.0.0.0/8'",
         "hyperv,vm,acl,agregar"),
        
        ("Remove-VMNetworkAdapterAcl", "Red - Hyper-V", "Quitar ACL de VM",
         "Remove-VMNetworkAdapterAcl -VMName 'NOMBRE_VM' -All",
         "Remove-VMNetworkAdapterAcl -VMName 'Web01' -All",
         "hyperv,vm,acl,quitar"),
        
        ("Get-VMNetworkAdapterIsolation", "Red - Hyper-V", "Ver aislamiento de VM",
         "Get-VMNetworkAdapterIsolation -VMName 'NOMBRE_VM'",
         "Get-VMNetworkAdapterIsolation -VMName 'Web01'",
         "hyperv,vm,aislamiento"),
        
        ("Set-VMNetworkAdapterIsolation", "Red - Hyper-V", "Configurar aislamiento",
         "Set-VMNetworkAdapterIsolation -VMName 'NOMBRE_VM' -IsolationMethod Vlan",
         "Set-VMNetworkAdapterIsolation -VMName 'Web01' -IsolationMethod Vlan",
         "hyperv,vm,aislamiento,configurar"),
        
        ("Get-VMSwitchExtensionStatisticsData", "Red - Hyper-V", "Ver estadísticas de switch",
         "Get-VMSwitchExtensionStatisticsData -VMSwitchName 'NOMBRE'",
         "Get-VMSwitchExtensionStatisticsData -VMSwitchName 'External'",
         "hyperv,switch,estadisticas"),
        
        ("Enable-VMSwitchExtension", "Red - Hyper-V", "Habilitar extensión de switch",
         "Enable-VMSwitchExtension -Name 'EXTENSION' -VMSwitchName 'SWITCH'",
         "Enable-VMSwitchExtension -Name 'Microsoft NDIS Capture Extension' -VMSwitchName 'External'",
         "hyperv,switch,extension"),
        
        ("Disable-VMSwitchExtension", "Red - Hyper-V", "Deshabilitar extensión",
         "Disable-VMSwitchExtension -Name 'EXTENSION' -VMSwitchName 'SWITCH'",
         "Disable-VMSwitchExtension -Name 'Microsoft NDIS Capture Extension' -VMSwitchName 'External'",
         "hyperv,switch,extension"),
        
        ("Get-VMSwitchExtension", "Red - Hyper-V", "Ver extensiones de switch",
         "Get-VMSwitchExtension -VMSwitchName 'NOMBRE' | Select-Object Name, Enabled",
         "Get-VMSwitchExtension -VMSwitchName 'External'",
         "hyperv,switch,extensiones"),
        
        # RED - QUALITY OF SERVICE (QoS)
        ("Get-NetQosPolicy", "Red - QoS", "Ver políticas QoS",
         "Get-NetQosPolicy | Select-Object Name, FlowControl, PriorityValue",
         "Get-NetQosPolicy | Where-Object {$_.Enabled -eq $true}",
         "red,qos,politicas"),
        
        ("New-NetQosPolicy", "Red - QoS", "Crear política QoS",
         "New-NetQosPolicy -Name 'NOMBRE' -FlowControl Application -PriorityValue 3 -AppPathName 'RUTA_APP'",
         "New-NetQosPolicy -Name 'VoIP' -FlowControl Application -PriorityValue 5 -AppPathName 'C:\\Program Files\\VoIP\\app.exe'",
         "red,qos,crear"),
        
        ("Remove-NetQosPolicy", "Red - QoS", "Eliminar política QoS",
         "Remove-NetQosPolicy -Name 'NOMBRE'",
         "Remove-NetQosPolicy -Name 'VoIP'",
         "red,qos,eliminar"),
        
        ("Set-NetQosPolicy", "Red - QoS", "Modificar política QoS",
         "Set-NetQosPolicy -Name 'NOMBRE' -PriorityValue NUEVO_VALOR",
         "Set-NetQosPolicy -Name 'VoIP' -PriorityValue 6",
         "red,qos,modificar"),
        
        ("Enable-NetQosPolicy", "Red - QoS", "Habilitar política QoS",
         "Enable-NetQosPolicy -Name 'NOMBRE'",
         "Enable-NetQosPolicy -Name 'VoIP'",
         "red,qos,habilitar"),
        
        ("Disable-NetQosPolicy", "Red - QoS", "Deshabilitar política QoS",
         "Disable-NetQosPolicy -Name 'NOMBRE'",
         "Disable-NetQosPolicy -Name 'VoIP'",
         "red,qos,deshabilitar"),
        
        ("Get-NetQosFlowControl", "Red - QoS", "Ver configuración flow control",
         "Get-NetQosFlowControl | Select-Object Priority, Enabled",
         "Get-NetQosFlowControl",
         "red,qos,flowcontrol"),
        
        ("Set-NetQosFlowControl", "Red - QoS", "Configurar flow control",
         "Set-NetQosFlowControl -Priority 3 -Enabled $true",
         "Set-NetQosFlowControl -Priority 3,5 -Enabled $true",
         "red,qos,flowcontrol,configurar"),
        
        ("Get-NetQosTrafficClass", "Red - QoS", "Ver clases de tráfico",
         "Get-NetQosTrafficClass | Select-Object Name, Priority, BandwidthPercentage",
         "Get-NetQosTrafficClass",
         "red,qos,traffic,class"),
        
        ("New-NetQosTrafficClass", "Red - QoS", "Crear clase de tráfico",
         "New-NetQosTrafficClass -Name 'NOMBRE' -Priority VALUE -BandwidthPercentage PORCENTAJE",
         "New-NetQosTrafficClass -Name 'VoIP' -Priority 5 -BandwidthPercentage 20",
         "red,qos,traffic,class,crear"),
        
        ("Remove-NetQosTrafficClass", "Red - QoS", "Eliminar clase de tráfico",
         "Remove-NetQosTrafficClass -Name 'NOMBRE'",
         "Remove-NetQosTrafficClass -Name 'VoIP'",
         "red,qos,traffic,class,eliminar"),
        
        ("Get-NetQosDcbxSetting", "Red - QoS", "Ver configuración DCBX",
         "Get-NetQosDcbxSetting | Select-Object Willing, OperationalMode",
         "Get-NetQosDcbxSetting",
         "red,qos,dcbx"),
        
        ("Set-NetQosDcbxSetting", "Red - QoS", "Configurar DCBX",
         "Set-NetQosDcbxSetting -Willing $false",
         "Set-NetQosDcbxSetting -Willing $false -OperationalMode Local",
         "red,qos,dcbx,configurar"),
        
        ("Get-NetQosFcoeSetting", "Red - QoS", "Ver configuración FCoE",
         "Get-NetQosFcoeSetting | Select-Object Enabled, Priority",
         "Get-NetQosFcoeSetting",
         "red,qos,fcoe"),
        
        ("Set-NetQosFcoeSetting", "Red - QoS", "Configurar FCoE",
         "Set-NetQosFcoeSetting -Enabled $true -Priority 3",
         "Set-NetQosFcoeSetting -Enabled $true",
         "red,qos,fcoe,configurar"),
        
        ("Get-NetQosPfc", "Red - QoS", "Ver Priority Flow Control",
         "Get-NetQosPfc | Select-Object Priority, Enabled",
         "Get-NetQosPfc",
         "red,qos,pfc,priority"),
        
        ("Set-NetQosPfc", "Red - QoS", "Configurar PFC",
         "Set-NetQosPfc -Priority 3 -Enabled $true",
         "Set-NetQosPfc -Priority 3,5 -Enabled $true",
         "red,qos,pfc,configurar"),
        
        ("Get-NetQosEts", "Red - QoS", "Ver Enhanced Transmission Selection",
         "Get-NetQosEts | Select-Object TrafficClass, BandwidthPercentage",
         "Get-NetQosEts",
         "red,qos,ets,transmission"),
        
        ("Set-NetQosEts", "Red - QoS", "Configurar ETS",
         "Set-NetQosEts -TrafficClass 'NOMBRE' -BandwidthPercentage PORCENTAJE",
         "Set-NetQosEts -TrafficClass 'VoIP' -BandwidthPercentage 20",
         "red,qos,ets,configurar"),
        
        ("Get-NetQosStatistics", "Red - QoS", "Ver estadísticas QoS",
         "Get-NetQosStatistics | Select-Object Priority, TransmittedBytes, ReceivedBytes",
         "Get-NetQosStatistics",
         "red,qos,estadisticas"),
        
        ("Clear-NetQosStatistics", "Red - QoS", "Resetear estadísticas QoS",
         "Clear-NetQosStatistics",
         "Clear-NetQosStatistics",
         "red,qos,estadisticas,reset"),
        
        # RED - ISCSI
        ("Get-IscsiTarget", "Red - iSCSI", "Ver targets iSCSI",
         "Get-IscsiTarget | Select-Object NodeAddress, TargetPortalAddress",
         "Get-IscsiTarget",
         "red,iscsi,targets"),
        
        ("Get-IscsiConnection", "Red - iSCSI", "Ver conexiones iSCSI activas",
         "Get-IscsiConnection | Select-Object InitiatorAddress, TargetAddress, State",
         "Get-IscsiConnection",
         "red,iscsi,conexiones"),
        
        ("Get-IscsiSession", "Red - iSCSI", "Ver sesiones iSCSI",
         "Get-IscsiSession | Select-Object SessionIdentifier, TargetNodeAddress, IsConnected",
         "Get-IscsiSession",
         "red,iscsi,sesiones"),
        
        ("New-IscsiTargetPortal", "Red - iSCSI", "Agregar target portal",
         "New-IscsiTargetPortal -TargetPortalAddress 'IP' -TargetPortalPortNumber 3260",
         "New-IscsiTargetPortal -TargetPortalAddress '192.168.1.100' -TargetPortalPortNumber 3260",
         "red,iscsi,portal,agregar"),
        
        ("Remove-IscsiTargetPortal", "Red - iSCSI", "Quitar target portal",
         "Remove-IscsiTargetPortal -TargetPortalAddress 'IP'",
         "Remove-IscsiTargetPortal -TargetPortalAddress '192.168.1.100'",
         "red,iscsi,portal,quitar"),
        
        ("Get-IscsiTargetPortal", "Red - iSCSI", "Ver target portals",
         "Get-IscsiTargetPortal | Select-Object TargetPortalAddress, TargetPortalPortNumber",
         "Get-IscsiTargetPortal",
         "red,iscsi,portales"),
        
        ("Connect-IscsiTarget", "Red - iSCSI", "Conectar a target iSCSI",
         "Connect-IscsiTarget -NodeAddress 'IQN' -TargetPortalAddress 'IP'",
         "Connect-IscsiTarget -NodeAddress 'iqn.2000-01.com.example:target1' -TargetPortalAddress '192.168.1.100'",
         "red,iscsi,conectar"),
        
        ("Disconnect-IscsiTarget", "Red - iSCSI", "Desconectar target iSCSI",
         "Disconnect-IscsiTarget -NodeAddress 'IQN' -Confirm:$false",
         "Disconnect-IscsiTarget -NodeAddress 'iqn.2000-01.com.example:target1'",
         "red,iscsi,desconectar"),
        
        ("Set-IscsiChapSecret", "Red - iSCSI", "Configurar CHAP secret",
         "Set-IscsiChapSecret -ChapSecret 'SECRET' -SecondaryChapSecret 'SECRET2'",
         "Set-IscsiChapSecret -ChapSecret 'MySecret123'",
         "red,iscsi,chap,seguridad"),
        
        ("Get-IscsiServerTarget", "Red - iSCSI", "Ver targets del servidor (si es servidor)",
         "Get-IscsiServerTarget | Select-Object TargetName, LunMappings",
         "Get-IscsiServerTarget",
         "red,iscsi,servidor,targets"),
        
        ("New-IscsiServerTarget", "Red - iSCSI", "Crear target en servidor",
         "New-IscsiServerTarget -TargetName 'NOMBRE' -InitiatorIds 'IQN_INITIADOR'",
         "New-IscsiServerTarget -TargetName 'Target1' -InitiatorIds 'iqn.1991-05.com.microsoft:server1'",
         "red,iscsi,servidor,crear"),
        
        ("Remove-IscsiServerTarget", "Red - iSCSI", "Quitar target del servidor",
         "Remove-IscsiServerTarget -TargetName 'NOMBRE'",
         "Remove-IscsiServerTarget -TargetName 'Target1'",
         "red,iscsi,servidor,quitar"),
        
        ("Get-IscsiVirtualDisk", "Red - iSCSI", "Ver discos virtuales iSCSI",
         "Get-IscsiVirtualDisk | Select-Object Path, Size, DevicePath",
         "Get-IscsiVirtualDisk",
         "red,iscsi,disco,virtual"),
        
        ("New-IscsiVirtualDisk", "Red - iSCSI", "Crear disco virtual iSCSI",
         "New-IscsiVirtualDisk -Path 'RUTA\\DISCO.VHDX' -Size SIZE",
         "New-IscsiVirtualDisk -Path 'C:\\iSCSIVirtualDisks\\disk1.vhdx' -Size 100GB",
         "red,iscsi,disco,crear"),
        
        ("Resize-IscsiVirtualDisk", "Red - iSCSI", "Redimensionar disco iSCSI",
         "Resize-IscsiVirtualDisk -Path 'RUTA' -Size NUEVO_TAMAÑO",
         "Resize-IscsiVirtualDisk -Path 'C:\\iSCSIVirtualDisks\\disk1.vhdx' -Size 200GB",
         "red,iscsi,disco,redimensionar"),
        
        ("Get-IscsiVirtualDiskSnapshot", "Red - iSCSI", "Ver snapshots de disco",
         "Get-IscsiVirtualDiskSnapshot -Path 'RUTA'",
         "Get-IscsiVirtualDiskSnapshot -Path 'C:\\iSCSIVirtualDisks\\disk1.vhdx'",
         "red,iscsi,disco,snapshot"),
        
        ("Checkpoint-IscsiVirtualDisk", "Red - iSCSI", "Crear snapshot",
         "Checkpoint-IscsiVirtualDisk -Path 'RUTA' -SnapshotName 'NOMBRE'",
         "Checkpoint-IscsiVirtualDisk -Path 'C:\\disk1.vhdx' -SnapshotName 'BeforeUpdate'",
         "red,iscsi,disco,snapshot,crear"),
        
        # RED - SMB
        ("Get-SmbShare", "Red - SMB", "Ver shares SMB",
         "Get-SmbShare | Select-Object Name, Path, Description, ConcurrentUserLimit",
         "Get-SmbShare | Where-Object {$_.Name -notlike '*$*'}",
         "red,smb,shares,compartidos"),
        
        ("Get-SmbShareAccess", "Red - SMB", "Ver permisos de share",
         "Get-SmbShareAccess -Name 'SHARE' | Select-Object AccountName, AccessRight, AccessControlType",
         "Get-SmbShareAccess -Name 'Datos'",
         "red,smb,permisos,acceso"),
        
        ("Grant-SmbShareAccess", "Red - SMB", "Dar acceso a share",
         "Grant-SmbShareAccess -Name 'SHARE' -AccountName 'USUARIO' -AccessRight Full",
         "Grant-SmbShareAccess -Name 'Datos' -AccountName 'DOMAIN\\Usuario' -AccessRight Change",
         "red,smb,permisos,dar"),
        
        ("Revoke-SmbShareAccess", "Red - SMB", "Quitar acceso a share",
         "Revoke-SmbShareAccess -Name 'SHARE' -AccountName 'USUARIO' -Force",
         "Revoke-SmbShareAccess -Name 'Datos' -AccountName 'DOMAIN\\Usuario' -Force",
         "red,smb,permisos,quitar"),
        
        ("New-SmbShare", "Red - SMB", "Crear nuevo share",
         "New-SmbShare -Name 'NOMBRE' -Path 'RUTA' -FullAccess 'USUARIO'",
         "New-SmbShare -Name 'Backups' -Path 'D:\\Backups' -FullAccess 'Administrators'",
         "red,smb,crear,share"),
        
        ("Remove-SmbShare", "Red - SMB", "Eliminar share",
         "Remove-SmbShare -Name 'NOMBRE' -Force",
         "Remove-SmbShare -Name 'Share_Viejo' -Force",
         "red,smb,eliminar,share"),
        
        ("Set-SmbShare", "Red - SMB", "Configurar share",
         "Set-SmbShare -Name 'NOMBRE' -Description 'DESC' -ConcurrentUserLimit NUMERO",
         "Set-SmbShare -Name 'Datos' -Description 'Archivos compartidos' -ConcurrentUserLimit 10",
         "red,smb,configurar"),
        
        ("Get-SmbSession", "Red - SMB", "Ver sesiones SMB activas",
         "Get-SmbSession | Select-Object ClientComputerName, ClientUserName, OpenFiles",
         "Get-SmbSession | Where-Object {$_.OpenFiles -gt 0}",
         "red,smb,sesiones,activas"),
        
        ("Close-SmbSession", "Red - SMB", "Cerrar sesión SMB",
         "Close-SmbSession -ClientComputerName 'IP' -Force",
         "Close-SmbSession -ClientComputerName '192.168.1.50' -Force",
         "red,smb,sesion,cerrar"),
        
        ("Get-SmbOpenFile", "Red - SMB", "Ver archivos abiertos",
         "Get-SmbOpenFile | Select-Object Path, ClientComputerName, LockCount",
         "Get-SmbOpenFile | Where-Object {$_.LockCount -gt 0}",
         "red,smb,archivos,abiertos"),
        
        ("Close-SmbOpenFile", "Red - SMB", "Cerrar archivo abierto",
         "Close-SmbOpenFile -FileId ID -Force",
         "Close-SmbOpenFile -FileId 12345 -Force",
         "red,smb,archivo,cerrar"),
        
        ("Get-SmbServerConfiguration", "Red - SMB", "Ver configuración servidor SMB",
         "Get-SmbServerConfiguration | Select-Object EnableMultiChannel, AutoShareServerPath, AnnounceServer",
         "Get-SmbServerConfiguration",
         "red,smb,servidor,configuracion"),
        
        ("Set-SmbServerConfiguration", "Red - SMB", "Configurar servidor SMB",
         "Set-SmbServerConfiguration -EnableMultiChannel $true -AnnounceServer $true",
         "Set-SmbServerConfiguration -EnableMultiChannel $true",
         "red,smb,servidor,configurar"),
        
        ("Get-SmbClientConfiguration", "Red - SMB", "Ver configuración cliente SMB",
         "Get-SmbClientConfiguration | Select-Object EnableMultiChannel, EnableSecuritySignature",
         "Get-SmbClientConfiguration",
         "red,smb,cliente,configuracion"),
        
        ("Set-SmbClientConfiguration", "Red - SMB", "Configurar cliente SMB",
         "Set-SmbClientConfiguration -EnableMultiChannel $true",
         "Set-SmbClientConfiguration -EnableInsecureGuestLogons $false",
         "red,smb,cliente,configurar"),
        
        ("Get-SmbConnection", "Red - SMB", "Ver conexiones SMB del cliente",
         "Get-SmbConnection | Select-Object ServerName, ShareName, UserName, Dialect",
         "Get-SmbConnection",
         "red,smb,conexiones,cliente"),
        
        ("Remove-SmbConnection", "Red - SMB", "Quitar conexión SMB",
         "Remove-SmbConnection -ServerName 'SERVER' -ShareName 'SHARE'",
         "Remove-SmbConnection -ServerName 'FILESERVER' -ShareName 'Datos'",
         "red,smb,conexion,quitar"),
        
        ("Get-SmbMultichannelConnection", "Red - SMB", "Ver conexiones multicanal",
         "Get-SmbMultichannelConnection | Select-Object ServerName, ClientIp, ServerIp, Selected",
         "Get-SmbMultichannelConnection",
         "red,smb,multicanal,conexiones"),
        
        ("Get-SmbBandwidthLimit", "Red - SMB", "Ver límites de ancho de banda",
         "Get-SmbBandwidthLimit | Select-Object Category, MaximumBytesPerSecond",
         "Get-SmbBandwidthLimit",
         "red,smb,ancho,banda,limite"),
        
        ("Set-SmbBandwidthLimit", "Red - SMB", "Configurar límite de ancho de banda",
         "Set-SmbBandwidthLimit -Category Default -MaximumBytesPerSecond BYTES",
         "Set-SmbBandwidthLimit -Category Default -MaximumBytesPerSecond 100MB",
         "red,smb,ancho,banda,configurar"),
        
        ("Remove-SmbBandwidthLimit", "Red - SMB", "Quitar límite de ancho de banda",
         "Remove-SmbBandwidthLimit -Category Default",
         "Remove-SmbBandwidthLimit -Category Default",
         "red,smb,ancho,banda,quitar"),
        
        ("Test-SmbShare", "Red - SMB", "Testear share SMB",
         "Test-SmbShare -Name 'SHARE' -ServerName 'SERVER'",
         "Test-SmbShare -Name 'Datos' -ServerName 'FILESERVER'",
         "red,smb,test,share"),
        
        ("Get-SmbDelegation", "Red - SMB", "Ver configuración de delegación",
         "Get-SmbDelegation | Select-Object Enabled, DelegationType",
         "Get-SmbDelegation",
         "red,smb,delegacion"),
        
        ("Enable-SmbDelegation", "Red - SMB", "Habilitar delegación SMB",
         "Enable-SmbDelegation",
         "Enable-SmbDelegation",
         "red,smb,delegacion,habilitar"),
        
        ("Disable-SmbDelegation", "Red - SMB", "Deshabilitar delegación SMB",
         "Disable-SmbDelegation",
         "Disable-SmbDelegation",
         "red,smb,delegacion,deshabilitar"),
        
        ("Get-SmbWitnessClient", "Red - SMB", "Ver clientes witness",
         "Get-SmbWitnessClient | Select-Object ClientName, NetworkInterfaceIndex",
         "Get-SmbWitnessClient",
         "red,smb,witness,clientes"),
        
        ("Get-SmbStatistics", "Red - SMB", "Ver estadísticas SMB",
         "Get-SmbStatistics | Select-Object BytesReceived, BytesTransmitted, OperationsReceived",
         "Get-SmbStatistics",
         "red,smb,estadisticas"),
        
        ("Clear-SmbStatistics", "Red - SMB", "Resetear estadísticas SMB",
         "Clear-SmbStatistics",
         "Clear-SmbStatistics",
         "red,smb,estadisticas,reset"),
        
        ("Get-SmbServerNetworkInterface", "Red - SMB", "Ver interfaces de red SMB",
         "Get-SmbServerNetworkInterface | Select-Object InterfaceAlias, IpAddress, SmbNetwork",
         "Get-SmbServerNetworkInterface",
         "red,smb,interfaces,red"),
        
        ("Set-SmbServerNetworkInterface", "Red - SMB", "Configurar interfaces SMB",
         "Set-SmbServerNetworkInterface -InterfaceAlias 'Ethernet' -SmbNetwork $true",
         "Set-SmbServerNetworkInterface -InterfaceAlias 'Ethernet' -SmbNetwork $true",
         "red,smb,interfaces,configurar"),
        
        # RED - BRANCHCACHE
        ("Get-BCCache", "Red - BranchCache", "Ver configuración BranchCache",
         "Get-BCCache | Select-Object CacheMode, CacheSize, HighWaterMark",
         "Get-BCCache",
         "red,branchcache,cache"),
        
        ("Set-BCCache", "Red - BranchCache", "Configurar BranchCache",
         "Set-BCCache -CacheMode Local -CacheSize 10GB",
         "Set-BCCache -CacheMode Distributed -CacheSize 20GB",
         "red,branchcache,configurar"),
        
        ("Clear-BCCache", "Red - BranchCache", "Limpiar cache BranchCache",
         "Clear-BCCache",
         "Clear-BCCache",
         "red,branchcache,limpiar"),
        
        ("Get-BCStatus", "Red - BranchCache", "Ver estado BranchCache",
         "Get-BCStatus | Select-Object CacheMode, ServiceStatus",
         "Get-BCStatus",
         "red,branchcache,estado"),
        
        ("Enable-BCLocal", "Red - BranchCache", "Habilitar BranchCache local",
         "Enable-BCLocal",
         "Enable-BCLocal",
         "red,branchcache,habilitar,local"),
        
        ("Enable-BCDistributed", "Red - BranchCache", "Habilitar BranchCache distribuido",
         "Enable-BCDistributed",
         "Enable-BCDistributed",
         "red,branchcache,habilitar,distribuido"),
        
        ("Enable-BCHostedServer", "Red - BranchCache", "Habilitar como servidor hosted",
         "Enable-BCHostedServer",
         "Enable-BCHostedServer",
         "red,branchcache,habilitar,servidor"),
        
        ("Enable-BCHostedClient", "Red - BranchCache", "Habilitar como cliente hosted",
         "Enable-BCHostedClient -HostServerName 'SERVER'",
         "Enable-BCHostedClient -HostServerName 'BCSERVER'",
         "red,branchcache,habilitar,cliente"),
        
        ("Disable-BC", "Red - BranchCache", "Deshabilitar BranchCache",
         "Disable-BC",
         "Disable-BC",
         "red,branchcache,deshabilitar"),
        
        ("Get-BCSecretKey", "Red - BranchCache", "Ver clave secreta",
         "Get-BCSecretKey",
         "Get-BCSecretKey",
         "red,branchcache,clave,seguridad"),
        
        ("Set-BCSecretKey", "Red - BranchCache", "Configurar clave secreta",
         "Set-BCSecretKey -SecretKey 'CLAVE'",
         "Set-BCSecretKey -SecretKey 'MySecretKey123'",
         "red,branchcache,clave,configurar"),
        
        ("Export-BCCachePackage", "Red - BranchCache", "Exportar paquete de cache",
         "Export-BCCachePackage -Path 'RUTA' -ContentId 'ID'",
         "Export-BCCachePackage -Path 'C:\\Temp' -ContentId '12345'",
         "red,branchcache,exportar,paquete"),
        
        ("Import-BCCachePackage", "Red - BranchCache", "Importar paquete de cache",
         "Import-BCCachePackage -Path 'RUTA\\PAQUETE'",
         "Import-BCCachePackage -Path 'C:\\Temp\\cache.pkg'",
         "red,branchcache,importar,paquete"),
        
        ("Add-BCDataCacheExtension", "Red - BranchCache", "Agregar extensión de cache",
         "Add-BCDataCacheExtension -CacheSize 50GB -StorageType SSD",
         "Add-BCDataCacheExtension -CacheSize 50GB",
         "red,branchcache,extension,cache"),
        
        ("Get-BCDataCacheExtension", "Red - BranchCache", "Ver extensiones de cache",
         "Get-BCDataCacheExtension | Select-Object Size, StorageType",
         "Get-BCDataCacheExtension",
         "red,branchcache,extension,ver"),
        
        ("Remove-BCDataCacheExtension", "Red - BranchCache", "Quitar extensión de cache",
         "Remove-BCDataCacheExtension -StorageType SSD",
         "Remove-BCDataCacheExtension -StorageType SSD",
         "red,branchcache,extension,quitar"),
        
        ("Get-BCContentRetrieval", "Red - BranchCache", "Ver configuración de recuperación",
         "Get-BCContentRetrieval | Select-Object HttpRetrievalEnabled, SMBRetrievalEnabled",
         "Get-BCContentRetrieval",
         "red,branchcache,recuperacion"),
        
        ("Set-BCContentRetrieval", "Red - BranchCache", "Configurar recuperación",
         "Set-BCContentRetrieval -HttpRetrievalEnabled $true -SMBRetrievalEnabled $true",
         "Set-BCContentRetrieval -HttpRetrievalEnabled $true",
         "red,branchcache,recuperacion,configurar"),
        
        ("Get-BCNetworkConfiguration", "Red - BranchCache", "Ver configuración de red",
         "Get-BCNetworkConfiguration | Select-Object FirewallRulesEnabled, DiscoveryMode",
         "Get-BCNetworkConfiguration",
         "red,branchcache,red,configuracion"),
        
        ("Set-BCNetworkConfiguration", "Red - BranchCache", "Configurar red",
         "Set-BCNetworkConfiguration -FirewallRulesEnabled $true -DiscoveryMode WSDiscovery",
         "Set-BCNetworkConfiguration -FirewallRulesEnabled $true",
         "red,branchcache,red,configurar"),
        
        ("Invoke-BCDiscovery", "Red - BranchCache", "Forzar descubrimiento",
         "Invoke-BCDiscovery",
         "Invoke-BCDiscovery",
         "red,branchcache,descubrimiento,forzar"),
        
        ("Get-BCServiceConfiguration", "Red - BranchCache", "Ver configuración de servicio",
         "Get-BCServiceConfiguration | Select-Object ServiceType, CacheSizePercent",
         "Get-BCServiceConfiguration",
         "red,branchcache,servicio,configuracion"),
        
        ("Set-BCServiceConfiguration", "Red - BranchCache", "Configurar servicio",
         "Set-BCServiceConfiguration -ServiceType HostedServer -CacheSizePercent 10",
         "Set-BCServiceConfiguration -CacheSizePercent 15",
         "red,branchcache,servicio,configurar"),
        
        ("Get-BCGPO", "Red - BranchCache", "Ver GPO de BranchCache",
         "Get-BCGPO",
         "Get-BCGPO",
         "red,branchcache,gpo,politicas"),
        
        ("Set-BCGPO", "Red - BranchCache", "Configurar GPO",
         "Set-BCGPO -CacheMode Distributed -CacheSizePercent 10",
         "Set-BCGPO -CacheMode Local",
         "red,branchcache,gpo,configurar"),
        
        # RED - DIRECTACCESS
        ("Get-DAConnectionStatus", "Red - DirectAccess", "Ver estado de conexión DA",
         "Get-DAConnectionStatus | Select-Object ConnectionStatus, NetworkLocation",
         "Get-DAConnectionStatus",
         "red,directaccess,estado"),
        
        ("Get-DAEntryPointTableItem", "Red - DirectAccess", "Ver entry points",
         "Get-DAEntryPointTableItem | Select-Object Name, Server, Enabled",
         "Get-DAEntryPointTableItem",
         "red,directaccess,entrypoints"),
        
        ("Set-DAEntryPointTableItem", "Red - DirectAccess", "Configurar entry point",
         "Set-DAEntryPointTableItem -Name 'NOMBRE' -Enabled $true",
         "Set-DAEntryPointTableItem -Name 'DA-Server1' -Enabled $true",
         "red,directaccess,entrypoints,configurar"),
        
        ("Get-DAClientExperienceConfiguration", "Red - DirectAccess", "Ver configuración de experiencia",
         "Get-DAClientExperienceConfiguration | Select-Object CorporateResources, NlaServers",
         "Get-DAClientExperienceConfiguration",
         "red,directaccess,cliente,configuracion"),
        
        ("Set-DAClientExperienceConfiguration", "Red - DirectAccess", "Configurar experiencia",
         "Set-DAClientExperienceConfiguration -CorporateResources 'RECURSOS'",
         "Set-DAClientExperienceConfiguration -CorporateResources 'internal.company.com'",
         "red,directaccess,cliente,configurar"),
        
        ("Get-DASiteTableEntry", "Red - DirectAccess", "Ver entradas de sitio",
         "Get-DASiteTableEntry | Select-Object GPO, EntryType",
         "Get-DASiteTableEntry",
         "red,directaccess,sitios"),
        
        ("Add-DASiteTableEntry", "Red - DirectAccess", "Agregar entrada de sitio",
         "Add-DASiteTableEntry -GPO 'NOMBRE_GPO' -EntryType Production",
         "Add-DASiteTableEntry -GPO 'DirectAccess_GPO' -EntryType Production",
         "red,directaccess,sitios,agregar"),
        
        ("Remove-DASiteTableEntry", "Red - DirectAccess", "Quitar entrada de sitio",
         "Remove-DASiteTableEntry -GPO 'NOMBRE_GPO'",
         "Remove-DASiteTableEntry -GPO 'DirectAccess_GPO_Old'",
         "red,directaccess,sitios,quitar"),
        
        ("Get-DAMultiSiteConfiguration", "Red - DirectAccess", "Ver configuración multi-site",
         "Get-DAMultiSiteConfiguration | Select-Object Enabled, LoadBalancing",
         "Get-DAMultiSiteConfiguration",
         "red,directaccess,multisite"),
        
        ("Set-DAMultiSiteConfiguration", "Red - DirectAccess", "Configurar multi-site",
         "Set-DAMultiSiteConfiguration -Enabled $true -LoadBalancing DNS",
         "Set-DAMultiSiteConfiguration -Enabled $true",
         "red,directaccess,multisite,configurar"),
        
        ("Get-DATrafficMonitoringConfiguration", "Red - DirectAccess", "Ver configuración de monitoreo",
         "Get-DATrafficMonitoringConfiguration | Select-Object Enabled, ReportType",
         "Get-DATrafficMonitoringConfiguration",
         "red,directaccess,monitoreo"),
        
        ("Set-DATrafficMonitoringConfiguration", "Red - DirectAccess", "Configurar monitoreo",
         "Set-DATrafficMonitoringConfiguration -Enabled $true -ReportType Detailed",
         "Set-DATrafficMonitoringConfiguration -Enabled $true",
         "red,directaccess,monitoreo,configurar"),
        
        ("Get-DAGPOStatus", "Red - DirectAccess", "Ver estado de GPO",
         "Get-DAGPOStatus -GPOName 'NOMBRE_GPO'",
         "Get-DAGPOStatus -GPOName 'DirectAccess_GPO'",
         "red,directaccess,gpo,estado"),
        
        ("Invoke-DAGPORefresh", "Red - DirectAccess", "Forzar refresh de GPO DirectAccess",
         "Invoke-DAGPORefresh -GPOName 'NOMBRE_GPO'",
         "Invoke-DAGPORefresh -GPOName 'DirectAccess_GPO'",
         "red,directaccess,gpo,refresh"),
        
        ("Get-DAClientConfiguration", "Red - DirectAccess", "Ver configuración cliente DA",
         "Get-DAClientConfiguration | Select-Object Enabled, ConnectionType",
         "Get-DAClientConfiguration",
         "red,directaccess,cliente,configuracion"),
        
        ("Set-DAClientConfiguration", "Red - DirectAccess", "Configurar cliente DA",
         "Set-DAClientConfiguration -Enabled $true",
         "Set-DAClientConfiguration -Enabled $true -ConnectionType Remote",
         "red,directaccess,cliente,configurar"),
        
        ("Get-DAServerConfiguration", "Red - DirectAccess", "Ver configuración servidor DA",
         "Get-DAServerConfiguration | Select-Object Enabled, EntryPointType",
         "Get-DAServerConfiguration",
         "red,directaccess,servidor,configuracion"),
        
        ("Set-DAServerConfiguration", "Red - DirectAccess", "Configurar servidor DA",
         "Set-DAServerConfiguration -Enabled $true",
         "Set-DAServerConfiguration -EntryPointType DualStack",
         "red,directaccess,servidor,configurar"),
        
        ("Get-DARemoteAccessStatus", "Red - DirectAccess", "Ver estado Remote Access",
         "Get-DARemoteAccessStatus | Select-Object RemoteAccessStatus, LastError",
         "Get-DARemoteAccessStatus",
         "red,directaccess,remoteaccess,estado"),
        
        ("Get-DACertificate", "Red - DirectAccess", "Ver certificados DA",
         "Get-DACertificate -Type IPsec | Select-Object Subject, Thumbprint, ExpiryDate",
         "Get-DACertificate -Type IPsec",
         "red,directaccess,certificados,ipsec"),
        
        ("Export-DAConfiguration", "Red - DirectAccess", "Exportar configuración DA",
         "Export-DAConfiguration -Path 'RUTA\\config.xml'",
         "Export-DAConfiguration -Path 'C:\\Temp\\DA_config.xml'",
         "red,directaccess,exportar,configuracion"),
        
        ("Import-DAConfiguration", "Red - DirectAccess", "Importar configuración DA",
         "Import-DAConfiguration -Path 'RUTA\\config.xml'",
         "Import-DAConfiguration -Path 'C:\\Temp\\DA_config.xml'",
         "red,directaccess,importar,configuracion"),
        
        # RED - NETSH VARIOS
        ("netsh interface show", "Red - Netsh", "Ver interfaces de red",
         "netsh interface show interface",
         "netsh interface ipv4 show interfaces",
         "red,netsh,interfaces"),
        
        ("netsh interface set", "Red - Netsh", "Configurar estado de interfaz",
         "netsh interface set interface 'NOMBRE' admin=enabled",
         "netsh interface set interface 'Ethernet' admin=disabled",
         "red,netsh,habilitar,deshabilitar"),
        
        ("netsh interface rename", "Red - Netsh", "Renombrar interfaz",
         "netsh interface set interface name='VIEJO' newname='NUEVO'",
         "netsh interface set interface name='Ethernet 2' newname='Ethernet'",
         "red,netsh,rename,cambiar"),
        
        ("netsh interface ipv4 show", "Red - Netsh", "Ver config IPv4",
         "netsh interface ipv4 show config",
         "netsh interface ipv4 show addresses",
         "red,netsh,ipv4,config"),
        
        ("netsh interface ipv4 set", "Red - Netsh", "Configurar IP estática",
         "netsh interface ipv4 set address name='IFACE' static IP MASK GATEWAY",
         "netsh interface ipv4 set address name='Ethernet' static 192.168.1.100 255.255.255.0 192.168.1.1",
         "red,netsh,ipv4,estatica"),
        
        ("netsh interface ipv4 add dns", "Red - Netsh", "Agregar DNS",
         "netsh interface ipv4 add dns name='IFACE' address=DNS index=1",
         "netsh interface ipv4 add dns name='Ethernet' address=8.8.8.8 index=1",
         "red,netsh,dns,agregar"),
        
        ("netsh interface ipv4 delete dns", "Red - Netsh", "Eliminar DNS",
         "netsh interface ipv4 delete dns name='IFACE' address=DNS",
         "netsh interface ipv4 delete dns name='Ethernet' address=8.8.8.8",
         "red,netsh,dns,eliminar"),
        
        ("netsh interface ipv4 show dns", "Red - Netsh", "Ver DNS configurados",
         "netsh interface ipv4 show dns",
         "netsh interface ipv4 show dnsservers",
         "red,netsh,dns,ver"),
        
        ("netsh interface ipv6 show", "Red - Netsh", "Ver config IPv6",
         "netsh interface ipv6 show addresses",
         "netsh interface ipv6 show routes",
         "red,netsh,ipv6,config"),
        
        ("netsh interface ipv6 set", "Red - Netsh", "Configurar IPv6",
         "netsh interface ipv6 set address name='IFACE' ADDRESS/LENGTH",
         "netsh interface ipv6 set address name='Ethernet' 2001:db8::1/64",
         "red,netsh,ipv6,configurar"),
        
        ("netsh interface ipv6 add route", "Red - Netsh", "Agregar ruta IPv6",
         "netsh interface ipv6 add route PREFIX/LENGTH 'IFACE' GATEWAY",
         "netsh interface ipv6 add route ::/0 'Ethernet' fe80::1",
         "red,netsh,ipv6,ruta"),
        
        ("netsh interface ipv6 delete route", "Red - Netsh", "Eliminar ruta IPv6",
         "netsh interface ipv6 delete route PREFIX/LENGTH 'IFACE' GATEWAY",
         "netsh interface ipv6 delete route ::/0 'Ethernet' fe80::1",
         "red,netsh,ipv6,ruta,eliminar"),
        
        ("netsh advfirewall show", "Red - Netsh", "Ver estado firewall",
         "netsh advfirewall show allprofiles",
         "netsh advfirewall show currentprofile",
         "red,netsh,firewall,estado"),
        
        ("netsh advfirewall set", "Red - Netsh", "Configurar firewall",
         "netsh advfirewall set allprofiles state on",
         "netsh advfirewall set publicprofile state on",
         "red,netsh,firewall,configurar"),
        
        ("netsh advfirewall reset", "Red - Netsh", "Resetear firewall a default",
         "netsh advfirewall reset",
         "netsh advfirewall reset",
         "red,netsh,firewall,reset"),
        
        ("netsh advfirewall export", "Red - Netsh", "Exportar reglas firewall",
         "netsh advfirewall export 'RUTA\\firewall.wfw'",
         "netsh advfirewall export 'C:\\Temp\\firewall.wfw'",
         "red,netsh,firewall,exportar"),
        
        ("netsh advfirewall import", "Red - Netsh", "Importar reglas firewall",
         "netsh advfirewall import 'RUTA\\firewall.wfw'",
         "netsh advfirewall import 'C:\\Temp\\firewall.wfw'",
         "red,netsh,firewall,importar"),
        
        ("netsh http show", "Red - Netsh", "Ver config HTTP",
         "netsh http show servicestate",
         "netsh http show urlacl",
         "red,netsh,http,servicio"),
        
        ("netsh http add urlacl", "Red - Netsh", "Agregar URL ACL",
         "netsh http add urlacl url=http://+:PUERTO/ user=USUARIO",
         "netsh http add urlacl url=http://+:8080/ user=DOMAIN\\User",
         "red,netsh,http,acl"),
        
        ("netsh http delete urlacl", "Red - Netsh", "Eliminar URL ACL",
         "netsh http delete urlacl url=http://+:PUERTO/",
         "netsh http delete urlacl url=http://+:8080/",
         "red,netsh,http,acl,eliminar"),
        
        ("netsh rpc show", "Red - Netsh", "Ver config RPC",
         "netsh rpc show filter",
         "netsh rpc show filter",
         "red,netsh,rpc,filtro"),
        
        ("netsh int teredo show", "Red - Netsh", "Ver estado Teredo (IPv6 tunnel)",
         "netsh int teredo show state",
         "netsh int teredo show state",
         "red,netsh,teredo,ipv6,tunnel"),
        
        ("netsh int teredo set", "Red - Netsh", "Configurar Teredo",
         "netsh int teredo set state disabled",
         "netsh int teredo set state enterpriseclient",
         "red,netsh,teredo,configurar"),
        
        ("netsh int isatap show", "Red - Netsh", "Ver estado ISATAP",
         "netsh int isatap show state",
         "netsh int isatap show state",
         "red,netsh,isatap,tunnel"),
        
        ("netsh int isatap set", "Red - Netsh", "Configurar ISATAP",
         "netsh int isatap set state disabled",
         "netsh int isatap set state enabled",
         "red,netsh,isatap,configurar"),
        
        ("netsh int 6to4 show", "Red - Netsh", "Ver estado 6to4",
         "netsh int 6to4 show state",
         "netsh int 6to4 show state",
         "red,netsh,6to4,ipv6,tunnel"),
        
        ("netsh branchcache show", "Red - Netsh", "Ver estado BranchCache",
         "netsh branchcache show status",
         "netsh branchcache show status local",
         "red,netsh,branchcache,estado"),
        
        ("netsh branchcache set", "Red - Netsh", "Configurar BranchCache",
         "netsh branchcache set service mode=LOCAL",
         "netsh branchcache set service mode=DISTRIBUTED",
         "red,netsh,branchcache,configurar"),
        
        ("netsh branchcache reset", "Red - Netsh", "Resetear BranchCache",
         "netsh branchcache reset",
         "netsh branchcache reset",
         "red,netsh,branchcache,reset"),
        
        ("netsh nap show", "Red - Netsh", "Ver estado NAP (Network Access Protection)",
         "netsh nap show state",
         "netsh nap show state",
         "red,netsh,nap,estado"),
        
        ("netsh nap set", "Red - Netsh", "Configurar NAP",
         "netsh nap set enablement enable",
         "netsh nap set enablement disable",
         "red,netsh,nap,configurar"),
        
        ("netsh int tcp show", "Red - Netsh", "Ver config TCP",
         "netsh int tcp show global",
         "netsh int tcp show global",
         "red,netsh,tcp,global"),
        
        ("netsh int tcp set", "Red - Netsh", "Configurar TCP",
         "netsh int tcp set global autotuninglevel=normal",
         "netsh int tcp set global chimney=enabled",
         "red,netsh,tcp,configurar"),
        
        ("netsh int tcp reset", "Red - Netsh", "Resetear TCP stack",
         "netsh int tcp reset",
         "netsh int tcp reset",
         "red,netsh,tcp,reset"),
        
        ("netsh winsock show", "Red - Netsh", "Ver Winsock catalog",
         "netsh winsock show catalog",
         "netsh winsock show catalog",
         "red,netsh,winsock,catalog"),
        
        ("netsh winsock reset", "Red - Netsh", "Resetear Winsock (troubleshooting)",
         "netsh winsock reset",
         "netsh winsock reset",
         "red,netsh,winsock,reset,troubleshooting"),
        
        ("netsh int ip show", "Red - Netsh", "Ver config IP",
         "netsh int ip show config",
         "netsh int ip show addresses",
         "red,netsh,ip,config"),
        
        ("netsh int ip reset", "Red - Netsh", "Resetear stack TCP/IP",
         "netsh int ip reset 'RUTA\\resetlog.txt'",
         "netsh int ip reset C:\\Temp\\resetlog.txt",
         "red,netsh,ip,reset,troubleshooting"),
        
        ("netsh wlan show all", "Red - Netsh", "Ver toda la config WiFi",
         "netsh wlan show all",
         "netsh wlan show all",
         "red,netsh,wifi,todo"),
        
        ("netsh wlan set autoconfig", "Red - Netsh", "Configurar autoconnect WiFi",
         "netsh wlan set autoconfig enabled=yes interface='WIFI'",
         "netsh wlan set autoconfig enabled=yes interface='WiFi'",
         "red,netsh,wifi,autoconfig"),
        
        ("netsh wlan set hostednetwork", "Red - Netsh", "Configurar hotspot",
         "netsh wlan set hostednetwork mode=allow ssid=NOMBRE key=CLAVE",
         "netsh wlan set hostednetwork mode=allow ssid=MiHotspot key=Password123",
         "red,netsh,wifi,hotspot"),
        
        # RED - OBSOLETOS/LEGACY (para referencia)
        ("ipconfig /all", "Red - Legacy", "Configuración IP completa (CMD)",
         "ipconfig /all",
         "ipconfig /all | findstr 'DNS'",
         "ipconfig,red,cmd,info"),
        
        ("ipconfig /displaydns", "Red - Legacy", "Ver caché DNS",
         "ipconfig /displaydns",
         "ipconfig /displaydns | findstr 'Record'",
         "ipconfig,dns,cache,cmd"),
        
        ("ipconfig /renew all", "Red - Legacy", "Renovar todas las interfaces",
         "ipconfig /renew *",
         "ipconfig /renew",
         "ipconfig,dhcp,renew,cmd"),
        
        ("arp -a", "Red - Legacy", "Ver tabla ARP (CMD)",
         "arp -a",
         "arp -a | findstr '192.168'",
         "arp,tabla,cmd"),
        
        ("arp -d", "Red - Legacy", "Limpiar entrada ARP",
         "arp -d IP",
         "arp -d 192.168.1.50",
         "arp,limpiar,cmd"),
        
        ("arp -d *", "Red - Legacy", "Limpiar toda la tabla ARP",
         "arp -d *",
         "arp -d *",
         "arp,limpiar,todo,cmd"),
        
        ("nbtstat -n", "Red - Legacy", "Ver nombres NetBIOS locales",
         "nbtstat -n",
         "nbtstat -n",
         "netbios,nombres,cmd"),
        
        ("nbtstat -c", "Red - Legacy", "Ver caché NetBIOS",
         "nbtstat -c",
         "nbtstat -c",
         "netbios,cache,cmd"),
        
        ("nbtstat -R", "Red - Legacy", "Recargar caché NetBIOS",
         "nbtstat -R",
         "nbtstat -R",
         "netbios,cache,recargar,cmd"),
        
        ("nbtstat -a", "Red - Legacy", "Ver nombres NetBIOS remotos",
         "nbtstat -a NOMBRE_OR_IP",
         "nbtstat -a 192.168.1.50",
         "netbios,nombres,remoto,cmd"),
        
        ("netstat -an", "Red - Legacy", "Ver conexiones y puertos (CMD)",
         "netstat -an",
         "netstat -an | findstr 'LISTENING'",
         "netstat,puertos,conexiones,cmd"),
        
        ("netstat -ano", "Red - Legacy", "Ver conexiones con PID",
         "netstat -ano",
         "netstat -ano | findstr 'ESTABLISHED'",
         "netstat,puertos,pid,cmd"),
        
        ("netstat -b", "Red - Legacy", "Ver proceso dueño (requiere admin)",
         "netstat -b",
         "netstat -b | findstr 'chrome'",
         "netstat,proceso,pid,cmd"),
        
        ("netstat -r", "Red - Legacy", "Ver tabla de rutas",
         "netstat -r",
         "netstat -r",
         "netstat,rutas,cmd"),
        
        ("netstat -s", "Red - Legacy", "Estadísticas por protocolo",
         "netstat -s",
         "netstat -s -p tcp",
         "netstat,estadisticas,cmd"),
        
        ("tracert", "Red - Legacy", "Traceroute clásico",
         "tracert DESTINO",
         "tracert google.com",
         "tracert,rutas,saltos,cmd"),
        
        ("tracert -d", "Red - Legacy", "Traceroute sin resolver nombres",
         "tracert -d DESTINO",
         "tracert -d 8.8.8.8",
         "tracert,rapido,cmd"),
        
        ("pathping", "Red - Legacy", "Ping + Traceroute combinado",
         "pathping DESTINO",
         "pathping google.com",
         "pathping,ping,tracert,cmd"),
        
        ("getmac", "Red - Legacy", "Ver MAC addresses",
         "getmac /v",
         "getmac /s NOMBRE_PC",
         "getmac,mac,address,cmd"),
        
        ("hostname", "Red - Legacy", "Ver nombre del equipo",
         "hostname",
         "hostname",
         "hostname,nombre,equipo,cmd"),
        
        ("ping", "Red - Legacy", "Ping clásico",
         "ping DESTINO -n 4",
         "ping 192.168.1.1 -n 4",
         "ping,conectividad,cmd"),
        
        ("ping -t", "Red - Legacy", "Ping continuo",
         "ping DESTINO -t",
         "ping 192.168.1.1 -t",
         "ping,continuo,cmd"),
        
        ("ping -a", "Red - Legacy", "Ping con resolución de nombre",
         "ping -a IP",
         "ping -a 192.168.1.1",
         "ping,resolucion,nombre,cmd"),
        
        ("ping -l", "Red - Legacy", "Ping con tamaño personalizado",
         "ping DESTINO -l TAMAÑO",
         "ping 8.8.8.8 -l 1472",
         "ping,mtu,tamaño,cmd"),
        
        ("ping -f", "Red - Legacy", "Ping sin fragmentar",
         "ping DESTINO -f",
         "ping 8.8.8.8 -f -l 1472",
         "ping,fragmentar,mtu,cmd"),
        
        ("telnet", "Red - Legacy", "Telnet client (test de puertos)",
         "telnet HOST PUERTO",
         "telnet 192.168.1.1 22",
         "telnet,puerto,test,cmd"),
        
        ("powershell test-net", "Red - Legacy", "Alternativa moderna a telnet",
         "Test-NetConnection -ComputerName HOST -Port PUERTO",
         "Test-NetConnection -ComputerName google.com -Port 443",
         "test-netconnection,puerto,test"),
        
        ("wmic nic", "Red - Legacy", "Ver adapters con WMIC",
         "wmic nic get Name,MACAddress,NetEnabled",
         "wmic nic where NetEnabled=true get Name,MACAddress",
         "wmic,nic,adaptadores,cmd"),
        
        ("wmic nicconfig", "Red - Legacy", "Ver config de red con WMIC",
         "wmic nicconfig get IPAddress,IPSubnet,DefaultIPGateway",
         "wmic nicconfig where IPEnabled=true get MACAddress,IPAddress",
         "wmic,nicconfig,ip,cmd"),
        
        ("wmic path win32_networkadapter", "Red - Legacy", "Info detallada de adapters",
         "wmic path win32_networkadapter where PhysicalAdapter=true get Name,MACAddress,Speed",
         "wmic path win32_networkadapter get Name,NetConnectionStatus",
         "wmic,networkadapter,detalles,cmd"),
        
        ("sc query", "Red - Legacy", "Ver servicios (CMD)",
         "sc query | findstr 'RUNNING'",
         "sc query Dhcp",
         "sc,servicios,cmd"),
        
        ("sc qc", "Red - Legacy", "Ver config de servicio",
         "sc qc NOMBRE_SERVICIO",
         "sc qc Dhcp",
         "sc,servicio,config,cmd"),
        
        ("sc config", "Red - Legacy", "Configurar servicio",
         "sc config NOMBRE start= auto",
         "sc config Dhcp start= auto",
         "sc,servicio,configurar,cmd"),
        
        ("sc start", "Red - Legacy", "Iniciar servicio",
         "sc start NOMBRE_SERVICIO",
         "sc start Dhcp",
         "sc,servicio,iniciar,cmd"),
        
        ("sc stop", "Red - Legacy", "Detener servicio",
         "sc stop NOMBRE_SERVICIO",
         "sc stop Spooler",
         "sc,servicio,detener,cmd"),
        
        ("taskkill", "Red - Legacy", "Matar proceso por nombre",
         "taskkill /IM PROCESO.exe /F",
         "taskkill /IM chrome.exe /F",
         "taskkill,proceso,matar,cmd"),
        
        ("taskkill /PID", "Red - Legacy", "Matar proceso por PID",
         "taskkill /PID NUMERO /F",
         "taskkill /PID 1234 /F",
         "taskkill,pid,proceso,cmd"),
        
        ("driverquery", "Red - Legacy", "Ver drivers instalados",
         "driverquery /v",
         "driverquery /fo table",
         "driverquery,drivers,cmd"),
        
        ("pnputil", "Red - Legacy", "Gestionar drivers PnP",
         "pnputil /enum-drivers",
         "pnputil /scan-devices",
         "pnputil,drivers,pnp,cmd"),
        
        ("devcon", "Red - Legacy", "Device Console (necesita descarga)",
         "devcon find *",
         "devcon status *",
         "devcon,devices,hardware,cmd"),
        
        ("devcon find", "Red - Legacy", "Buscar dispositivos",
         "devcon find '=Net' ",
         "devcon find 'PCI\\*'",
         "devcon,find,buscar,cmd"),
        
        ("devcon enable", "Red - Legacy", "Habilitar dispositivo",
         "devcon enable 'ID_DISPOSITIVO'",
         "devcon enable 'PCI\\VEN_8086&DEV_*'",
         "devcon,enable,habilitar,cmd"),
        
        ("devcon disable", "Red - Legacy", "Deshabilitar dispositivo",
         "devcon disable 'ID_DISPOSITIVO'",
         "devcon disable 'PCI\\VEN_8086&DEV_*'",
         "devcon,disable,deshabilitar,cmd"),
        
        ("devcon restart", "Red - Legacy", "Reiniciar dispositivo",
         "devcon restart 'ID_DISPOSITIVO'",
         "devcon restart 'PCI\\VEN_8086&DEV_*'",
         "devcon,restart,reiniciar,cmd"),
        
        ("bcdedit", "Red - Legacy", "Ver config de boot",
         "bcdedit /enum",
         "bcdedit /enum all",
         "bcdedit,boot,arranque,cmd"),
        
        ("bootrec", "Red - Legacy", "Reparar boot (desde recovery)",
         "bootrec /fixmbr",
         "bootrec /rebuildbcd",
         "bootrec,boot,reparar,cmd"),
        
        ("sfc /scannow", "Red - Legacy", "System File Checker",
         "sfc /scannow",
         "sfc /verifyonly",
         "sfc,system,files,reparar,cmd"),
        
        ("dism", "Red - Legacy", "Deployment Image Servicing",
         "DISM /Online /Cleanup-Image /CheckHealth",
         "DISM /Online /Cleanup-Image /RestoreHealth",
         "dism,imagen,sistema,reparar,cmd"),
        
        ("chkdsk", "Red - Legacy", "Check disk",
         "chkdsk C: /f",
         "chkdsk D: /f /r",
         "chkdsk,disco,errores,cmd"),
        
        ("cipher", "Red - Legacy", "Cifrado EFS y limpieza",
         "cipher /w:C:\\",
         "cipher /e RUTA",
         "cipher,encrypt,limpieza,cmd"),
        
        ("compact", "Red - Legacy", "Compresión NTFS",
         "compact /c RUTA",
         "compact /u RUTA",
         "compact,ntfs,compresion,cmd"),
        
        ("fsutil", "Red - Legacy", "File System Utility",
         "fsutil fsinfo drives",
         "fsutil file queryallocranges RUTA",
         "fsutil,filesystem,utilidad,cmd"),
        
        ("vol", "Red - Legacy", "Ver volumen",
         "vol C:",
         "vol",
         "vol,volumen,disco,cmd"),
        
        ("label", "Red - Legacy", "Cambiar etiqueta de volumen",
         "label C: ETIQUETA",
         "label D: Datos",
         "label,volumen,etiqueta,cmd"),
        
        ("subst", "Red - Legacy", "Mapear carpeta como drive",
         "subst X: C:\\RUTA\\CARPETA",
         "subst X: /d",
         "subst,drive,mapeo,cmd"),
        
        ("mklink", "Red - Legacy", "Crear symbolic link",
         "mklink ENLACE DESTINO",
         "mklink /D Enlace C:\\Carpeta",
         "mklink,symlink,enlace,cmd"),
        
        ("robocopy", "Red - Legacy", "Robust File Copy",
         "robocopy ORIGEN DESTINO /MIR /Z",
         "robocopy C:\\Datos D:\\Backup /MIR /Z /R:3",
         "robocopy,copy,backup,cmd"),
        
        ("xcopy", "Red - Legacy", "Extended Copy",
         "xcopy ORIGEN DESTINO /E /H /K",
         "xcopy C:\\Datos D:\\Backup /E /H /K /Y",
         "xcopy,copy,cmd"),
        
        ("move", "Red - Legacy", "Mover archivos",
         "move ORIGEN DESTINO",
         "move C:\\Temp\\* D:\\Backup\\",
         "move,mover,archivos,cmd"),
        
        ("del", "Red - Legacy", "Eliminar archivos",
         "del /F /Q ARCHIVO",
         "del /S /Q C:\\Temp\\*",
         "del,eliminar,borrar,cmd"),
        
        ("rmdir", "Red - Legacy", "Eliminar directorios",
         "rmdir /S /Q CARPETA",
         "rmdir /S /Q C:\\Temp",
         "rmdir,eliminar,carpeta,cmd"),
        
        ("attrib", "Red - Legacy", "Ver/cambiar atributos",
         "attrib ARCHIVO",
         "attrib -H -S -R ARCHIVO",
         "attrib,atributos,archivo,cmd"),
        
        ("takeown", "Red - Legacy", "Tomar ownership",
         "takeown /F ARCHIVO",
         "takeown /R /F C:\\Carpeta",
         "takeown,ownership,permisos,cmd"),
        
        ("icacls", "Red - Legacy", "Ver/cambiar ACLs",
         "icacls ARCHIVO",
         "icacls ARCHIVO /grant USUARIO:F",
         "icacls,permisos,acl,cmd"),
        
        ("whoami", "Red - Legacy", "Ver usuario actual",
         "whoami",
         "whoami /all",
         "whoami,usuario,identidad,cmd"),
        
        ("whoami /groups", "Red - Legacy", "Ver grupos del usuario",
         "whoami /groups",
         "whoami /groups | findstr 'Admin'",
         "whoami,grupos,membresia,cmd"),
        
        ("whoami /priv", "Red - Legacy", "Ver privilegios",
         "whoami /priv",
         "whoami /priv | findstr 'Enabled'",
         "whoami,privilegios,permisos,cmd"),
        
        ("query user", "Red - Legacy", "Ver sesiones de usuario",
         "query user",
         "query user /server:NOMBRE",
         "query,user,sesiones,cmd"),
        
        ("qwinsta", "Red - Legacy", "Query sessions (alternativa)",
         "qwinsta",
         "qwinsta /server:NOMBRE",
         "qwinsta,sesiones,terminal,cmd"),
        
        ("rwinsta", "Red - Legacy", "Reset session",
         "rwinsta NUMERO_SESSION",
         "rwinsta 2",
         "rwinsta,reset,sesion,cmd"),
        
        ("logoff", "Red - Legacy", "Cerrar sesión",
         "logoff NUMERO_SESSION",
         "logoff 2",
         "logoff,sesion,cerrar,cmd"),
        
        ("shutdown", "Red - Legacy", "Apagar/reiniciar",
         "shutdown /s /t 0",
         "shutdown /r /t 60",
         "shutdown,apagar,reiniciar,cmd"),
        
        ("shutdown /m", "Red - Legacy", "Shutdown remoto",
         "shutdown /m \\NOMBRE /s /t 0",
         "shutdown /m \\192.168.1.50 /s /t 0",
         "shutdown,remoto,apagar,cmd"),
        
        ("msg", "Red - Legacy", "Enviar mensaje a usuario",
         "msg USUARIO MENSAJE",
         "msg * 'Sistema se reiniciará en 5 minutos'",
         "msg,mensaje,usuario,cmd"),
        
        ("net use", "Red - Legacy", "Mapear drive de red",
         "net use Z: \\\\SERVER\\SHARE",
         "net use Z: \\FILESERVER\\Datos /persistent:yes",
         "net,use,mapeo,red,cmd"),
        
        ("net use delete", "Red - Legacy", "Quitar mapeo de red",
         "net use Z: /delete",
         "net use * /delete",
         "net,use,eliminar,mapeo,cmd"),
        
        ("net view", "Red - Legacy", "Ver recursos compartidos",
         "net view \\NOMBRE",
         "net view \\FILESERVER",
         "net,view,compartidos,red,cmd"),
        
        ("net share", "Red - Legacy", "Ver/crear shares",
         "net share",
         "net share ShareName=C:\\Datos",
         "net,share,compartidos,cmd"),
        
        ("net session", "Red - Legacy", "Ver sesiones de red",
         "net session",
         "net session \\CLIENTE",
         "net,session,sesiones,cmd"),
        
        ("net file", "Red - Legacy", "Ver archivos abiertos",
         "net file",
         "net file ID /close",
         "net,file,archivos,cmd"),
        
        ("net statistics", "Red - Legacy", "Estadísticas de red",
         "net statistics workstation",
         "net statistics server",
         "net,statistics,estadisticas,cmd"),
        
        ("net config", "Red - Legacy", "Ver configuración de red",
         "net config workstation",
         "net config server",
         "net,config,configuracion,cmd"),
        
        ("net accounts", "Red - Legacy", "Ver políticas de cuenta",
         "net accounts",
         "net accounts /domain",
         "net,accounts,cuentas,politicas,cmd"),
        
        ("net localgroup", "Red - Legacy", "Gestionar grupos locales",
         "net localgroup Administrators",
         "net localgroup Administrators /add USUARIO",
         "net,localgroup,grupos,cmd"),
        
        ("net user", "Red - Legacy", "Gestionar usuarios",
         "net user USUARIO",
         "net user USUARIO /active:yes",
         "net,user,usuarios,cmd"),
        
        ("net group", "Red - Legacy", "Gestionar grupos (domain)",
         "net group 'Domain Admins' /domain",
         "net group 'Domain Admins' USUARIO /add /domain",
         "net,group,grupos,domain,cmd"),
        
        ("dsquery", "Red - Legacy", "Query Active Directory",
         "dsquery user -name '*Juan*'",
         "dsquery computer -limit 10",
         "dsquery,active directory,domain,cmd"),
        
        ("dsget", "Red - Legacy", "Obtener info de AD",
         "dsget user DN -email -dept",
         "dsget computer DN -dnsname",
         "dsget,active directory,domain,cmd"),
        
        ("dsmod", "Red - Legacy", "Modificar objetos AD",
         "dsmod user DN -disabled no",
         "dsmod computer DN -disabled yes",
         "dsmod,active directory,domain,modificar,cmd"),
        
        ("dsmgmt", "Red - Legacy", "Gestión de AD (DC)",
         "dsmgmt",
         "dsmgmt activate instance ntds",
         "dsmgmt,active directory,domain,gestion,cmd"),
        
        ("repadmin", "Red - Legacy", "Replicación AD",
         "repadmin /showrepl",
         "repadmin /replsummary",
         "repadmin,active directory,replicacion,cmd"),
        
        ("dcdiag", "Red - Legacy", "Diagnóstico de Domain Controller",
         "dcdiag /v",
         "dcdiag /test:connectivity",
         "dcdiag,active directory,dc,diagnostico,cmd"),
        
        ("gpresult", "Red - Legacy", "Ver GPOs aplicadas",
         "gpresult /r",
         "gpresult /h reporte.html",
         "gpresult,gpo,politicas,cmd"),
        
        ("gpupdate", "Red - Legacy", "Actualizar GPOs",
         "gpupdate /force",
         "gpupdate /target:computer /force",
         "gpupdate,gpo,politicas,actualizar,cmd"),
        
        ("secedit", "Red - Legacy", "Security Configuration",
         "secedit /export /cfg config.inf",
         "secedit /configure /db sec.sdb /cfg config.inf",
         "secedit,seguridad,configuracion,cmd"),
        
        ("auditpol", "Red - Legacy", "Políticas de auditoría",
         "auditpol /get /category:*",
         "auditpol /set /category:'Logon' /success:enable",
         "auditpol,auditoria,politicas,cmd"),
        
        ("certutil", "Red - Legacy", "Utilidad de certificados",
         "certutil -scinfo",
         "certutil -viewstore -enterprise My",
         "certutil,certificados,seguridad,cmd"),
        
        ("certutil -hash", "Red - Legacy", "Calcular hash de archivo",
         "certutil -hashfile ARCHIVO SHA256",
         "certutil -hashfile C:\\archivo.exe SHA256",
         "certutil,hash,checksum,cmd"),
        
        ("bitsadmin", "Red - Legacy", "Background Intelligent Transfer",
         "bitsadmin /list /allusers",
         "bitsadmin /transfer 'Job' URL DESTINO",
         "bitsadmin,transfer,descarga,cmd"),
        
        ("wusa", "Red - Legacy", "Windows Update Standalone",
         "wusa KB5005565.msu /quiet /norestart",
         "wusa KB5005565.msu /uninstall",
         "wusa,update,instalacion,cmd"),
        
        ("wuauclt", "Red - Legacy", "Windows Update Agent (legacy)",
         "wuauclt /detectnow",
         "wuauclt /updatenow",
         "wuauclt,update,windows,cmd"),
        
        ("usoclient", "Red - Legacy", "Update Session Orchestrator",
         "usoclient StartScan",
         "usoclient StartInstall",
         "usoclient,update,windows,cmd"),
        
        ("powercfg", "Red - Legacy", "Configuración de energía",
         "powercfg /a",
         "powercfg /batteryreport",
         "powercfg,energia,power,cmd"),
        
        ("powercfg /devicequery", "Red - Legacy", "Ver dispositivos wake",
         "powercfg /devicequery wake_armed",
         "powercfg /devicequery wake_from_any",
         "powercfg,wake,dispositivos,cmd"),
        
        ("powercfg /requests", "Red - Legacy", "Ver requests que previenen sleep",
         "powercfg /requests",
         "powercfg /requests",
         "powercfg,sleep,requests,cmd"),
        
        ("driverquery /si", "Red - Legacy", "Ver drivers no firmados",
         "driverquery /si",
         "driverquery /si /fo table",
         "driverquery,drivers,firma,cmd"),
        
        ("verifier", "Red - Legacy", "Driver Verifier Manager",
         "verifier /query",
         "verifier /standard /all",
         "verifier,drivers,verificacion,cmd"),
        
        ("reliability", "Red - Legacy", "Reliability Monitor",
         "reliability",
         "reliability",
         "reliability,estabilidad,monitor,cmd"),
        
        ("perfmon", "Red - Legacy", "Performance Monitor",
         "perfmon",
         "perfmon /report",
         "perfmon,rendimiento,monitor,cmd"),
        
        ("resmon", "Red - Legacy", "Resource Monitor",
         "resmon",
         "resmon",
         "resmon,recursos,monitor,cmd"),
        
        ("taskmgr", "Red - Legacy", "Task Manager",
         "taskmgr",
         "taskmgr",
         "taskmgr,procesos,task,cmd"),
        
        ("eventvwr", "Red - Legacy", "Event Viewer",
         "eventvwr.msc",
         "eventvwr",
         "eventvwr,logs,eventos,cmd"),
        
        ("services.msc", "Red - Legacy", "Services Manager",
         "services.msc",
         "services.msc",
         "services,servicios,manager,cmd"),
        
        ("compmgmt.msc", "Red - Legacy", "Computer Management",
         "compmgmt.msc",
         "compmgmt.msc /s=\\NOMBRE",
         "compmgmt,administracion,equipo,cmd"),
        
        ("devmgmt.msc", "Red - Legacy", "Device Manager",
         "devmgmt.msc",
         "devmgmt.msc",
         "devmgmt,dispositivos,manager,cmd"),
        
        ("diskmgmt.msc", "Red - Legacy", "Disk Management",
         "diskmgmt.msc",
         "diskmgmt.msc",
         "diskmgmt,discos,management,cmd"),
        
        ("regedit", "Red - Legacy", "Registry Editor",
         "regedit",
         "regedit",
         "regedit,registro,editor,cmd"),
        
        ("reg query", "Red - Legacy", "Query registro",
         "reg query HKLM\\SOFTWARE\\Microsoft\\Windows",
         "reg query HKCU\\Software /s",
         "reg,query,registro,cmd"),
        
        ("reg add", "Red - Legacy", "Agregar clave registro",
         "reg add KEY /v VALOR /d DATOS",
         "reg add HKCU\\Software\\Test /v Nombre /d 'Juan'",
         "reg,add,registro,cmd"),
        
        ("reg delete", "Red - Legacy", "Eliminar clave registro",
         "reg delete KEY /v VALOR /f",
         "reg delete HKCU\\Software\\Test /v Nombre /f",
         "reg,delete,registro,cmd"),
        
        ("reg export", "Red - Legacy", "Exportar registro",
         "reg export KEY ARCHIVO.reg",
         "reg export HKCU\\Software\\Test backup.reg",
         "reg,export,registro,backup,cmd"),
        
        ("reg import", "Red - Legacy", "Importar registro",
         "reg import ARCHIVO.reg",
         "reg import backup.reg",
         "reg,import,registro,restaurar,cmd"),
        
        ("msinfo32", "Red - Legacy", "System Information",
         "msinfo32",
         "msinfo32 /report archivo.txt",
         "msinfo32,sistema,informacion,cmd"),
        
        ("dxdiag", "Red - Legacy", "DirectX Diagnostic",
         "dxdiag",
         "dxdiag /t archivo.txt",
         "dxdiag,directx,diagnostico,cmd"),
        
        ("mrt", "Red - Legacy", "Malicious Software Removal",
         "mrt",
         "mrt /q",
         "mrt,malware,removal,cmd"),
        
        ("mbsa", "Red - Legacy", "Microsoft Baseline Security",
         "mbsacli /hf",
         "mbsacli /target IP",
         "mbsa,seguridad,baseline,cmd"),
        
        ("psexec", "Red - Legacy", "PsExec de Sysinternals",
         "psexec \\NOMBRE cmd",
         "psexec \\NOMBRE -u USUARIO -p PASS cmd",
         "psexec,remoto,ejecucion,sysinternals,cmd"),
        
        ("pslist", "Red - Legacy", "Listar procesos remoto",
         "pslist \\NOMBRE",
         "pslist \\NOMBRE -t",
         "pslist,procesos,remoto,sysinternals,cmd"),
        
        ("pskill", "Red - Legacy", "Matar proceso remoto",
         "pskill \\NOMBRE PROCESO",
         "pskill \\192.168.1.50 chrome",
         "pskill,procesos,matar,remoto,sysinternals,cmd"),
        
        ("psinfo", "Red - Legacy", "Info de sistema remoto",
         "psinfo \\NOMBRE",
         "psinfo \\192.168.1.50",
         "psinfo,info,sistema,remoto,sysinternals,cmd"),
        
        ("psgetsid", "Red - Legacy", "Obtener SID",
         "psgetsid \\NOMBRE",
         "psgetsid \\192.168.1.50",
         "psgetsid,sid,usuario,sysinternals,cmd"),
        
        ("pspasswd", "Red - Legacy", "Cambiar password remoto",
         "pspasswd \\NOMBRE USUARIO NUEVA_PASS",
         "pspasswd \\192.168.1.50 admin NuevaPass123",
         "pspasswd,password,cambiar,remoto,sysinternals,cmd"),
        
        ("psfile", "Red - Legacy", "Ver archivos abiertos remoto",
         "psfile \\NOMBRE",
         "psfile \\192.168.1.50",
         "psfile,archivos,remoto,sysinternals,cmd"),
        
        ("psloggedon", "Red - Legacy", "Ver usuarios logueados",
         "psloggedon \\NOMBRE",
         "psloggedon \\192.168.1.50",
         "psloggedon,usuarios,sesiones,remoto,sysinternals,cmd"),
        
        ("psuptime", "Red - Legacy", "Ver uptime remoto",
         "psuptime \\NOMBRE",
         "psuptime \\192.168.1.50",
         "psuptime,uptime,tiempo,remoto,sysinternals,cmd"),
        
        ("accesschk", "Red - Legacy", "Ver permisos de acceso",
         "accesschk -u USUARIO ARCHIVO",
         "accesschk -u administrators c:\\",
         "accesschk,permisos,acceso,sysinternals,cmd"),
        
        ("autoruns", "Red - Legacy", "Ver autoarranque",
         "autoruns",
         "autoruns -c",
         "autoruns,autoarranque,startup,sysinternals,cmd"),
        
        ("procexp", "Red - Legacy", "Process Explorer",
         "procexp",
         "procexp64",
         "procexp,procesos,explorer,sysinternals,cmd"),
        
        ("procmon", "Red - Legacy", "Process Monitor",
         "procmon",
         "procmon64",
         "procmon,procesos,monitor,sysinternals,cmd"),
        
        ("tcpview", "Red - Legacy", "Ver conexiones TCP/UDP",
         "tcpview",
         "tcpview64",
         "tcpview,tcp,udp,conexiones,sysinternals,cmd"),
        
        ("handle", "Red - Legacy", "Ver handles abiertos",
         "handle -a ARCHIVO",
         "handle -p PROCESO",
         "handle,handles,archivos,sysinternals,cmd"),
        
        ("strings", "Red - Legacy", "Extraer strings de binarios",
         "strings ARCHIVO",
         "strings -n 10 ARCHIVO",
         "strings,binarios,texto,sysinternals,cmd"),
        
        ("sigcheck", "Red - Legacy", "Verificar firma de archivos",
         "sigcheck ARCHIVO",
         "sigcheck -a C:\\Windows\\System32\\*.exe",
         "sigcheck,firma,verificacion,sysinternals,cmd"),
        
        ("findstr", "Red - Legacy", "Buscar texto en archivos",
         "findstr /s /i 'TEXTO' *.txt",
         "findstr /m /s /i 'error' *.log",
         "findstr,buscar,texto,cmd"),
        
        ("more", "Red - Legacy", "Paginar salida",
         "type ARCHIVO | more",
         "dir | more",
         "more,paginar,salida,cmd"),
        
        ("type", "Red - Legacy", "Ver contenido de archivo",
         "type ARCHIVO",
         "type C:\\Windows\\win.ini",
         "type,ver,archivo,cmd"),
        
        ("echo", "Red - Legacy", "Mostrar texto o variables",
         "echo %USERNAME%",
         "echo Hola > archivo.txt",
         "echo,mostrar,variables,cmd"),
        
        ("set", "Red - Legacy", "Ver/modificar variables de entorno",
         "set",
         "set PATH=%PATH%;C:\\Nuevo",
         "set,variables,entorno,cmd"),
        
        ("setx", "Red - Legacy", "Set variables permanentes",
         "setx VAR VALOR",
         "setx PATH '%PATH%;C:\\Tools'",
         "setx,variables,entorno,permanente,cmd"),
        
        ("for", "Red - Legacy", "Loop en CMD",
         "for %i in (*.txt) do echo %i",
         "for /f %i in ('dir /b') do echo %i",
         "for,loop,bucle,cmd"),
        
        ("if", "Red - Legacy", "Condicional en CMD",
         "if exist ARCHIVO echo Existe",
         "if %ERRORLEVEL% neq 0 echo Error",
         "if,condicional,cmd"),
        
        ("goto", "Red - Legacy", "Saltos en batch",
         "goto LABEL",
         ":LABEL",
         "goto,salto,batch,cmd"),
        
        ("call", "Red - Legacy", "Llamar otro batch",
         "call OTRO.bat",
         "call :LABEL",
         "call,llamar,batch,cmd"),
        
        ("exit", "Red - Legacy", "Salir de CMD o script",
         "exit /b NUMERO",
         "exit",
         "exit,salir,cmd"),
        
        ("timeout", "Red - Legacy", "Pausa en segundos",
         "timeout /t 10",
         "timeout /t 10 /nobreak",
         "timeout,pausa,espera,cmd"),
        
        ("choice", "Red - Legacy", "Pedir selección al usuario",
         "choice /c YN /m 'Continuar?'",
         "choice /c ABC /n",
         "choice,seleccion,usuario,cmd"),
        
        ("pause", "Red - Legacy", "Pausar hasta tecla",
         "pause",
         "pause > nul",
         "pause,pausa,tecla,cmd"),
        
        ("cls", "Red - Legacy", "Limpiar pantalla",
         "cls",
         "cls",
         "cls,limpiar,pantalla,cmd"),
        
        ("color", "Red - Legacy", "Cambiar colores de consola",
         "color 0A",
         "color /?",
         "color,colores,consola,cmd"),
        
        ("title", "Red - Legacy", "Cambiar título de ventana",
         "title Mi Script",
         "title",
         "title,ventana,titulo,cmd"),
        
        ("prompt", "Red - Legacy", "Cambiar prompt",
         "prompt $P$G",
         "prompt $T[$D]$P$G",
         "prompt,cambiar,cmd,cmd"),
        
        ("mode", "Red - Legacy", "Configurar dispositivo",
         "mode con cols=80 lines=30",
         "mode com1 baud=9600",
         "mode,configurar,dispositivo,cmd"),
        
        ("chcp", "Red - Legacy", "Cambiar codepage",
         "chcp 65001",
         "chcp",
         "chcp,codepage,unicode,cmd"),
        
        ("cd", "Red - Legacy", "Cambiar directorio",
         "cd RUTA",
         "cd ..",
         "cd,directorio,cambiar,cmd"),
        
        ("dir", "Red - Legacy", "Listar directorio",
         "dir /a",
         "dir /s /b",
         "dir,listar,directorio,cmd"),
        
        ("tree", "Red - Legacy", "Ver árbol de directorios",
         "tree /f",
         "tree",
         "tree,arbol,directorios,cmd"),
        
        ("md", "Red - Legacy", "Crear directorio",
         "md NUEVA_CARPETA",
         "md C:\\Temp\\SubCarpeta",
         "md,crear,directorio,cmd"),
        
        ("rd", "Red - Legacy", "Quitar directorio",
         "rd CARPETA",
         "rd /s /q CARPETA",
         "rd,quitar,directorio,cmd"),
        
        ("copy", "Red - Legacy", "Copiar archivos",
         "copy ORIGEN DESTINO",
         "copy *.txt D:\\Backup\\",
         "copy,copiar,archivos,cmd"),
        
        ("ren", "Red - Legacy", "Renombrar archivo",
         "ren VIEJO.txt NUEVO.txt",
         "ren *.txt *.bak",
         "ren,rename,cambiar,cmd"),
        
        ("replace", "Red - Legacy", "Reemplazar archivos",
         "replace ORIGEN DESTINO /s",
         "replace C:\\New\\*.* C:\\Old\\ /u",
         "replace,reemplazar,archivos,cmd"),
        
        ("fc", "Red - Legacy", "Comparar archivos",
         "fc ARCHIVO1 ARCHIVO2",
         "fc /b ARCHIVO1 ARCHIVO2",
         "fc,comparar,diff,cmd"),
        
        ("comp", "Red - Legacy", "Comparar archivos (binario)",
         "comp ARCHIVO1 ARCHIVO2",
         "comp",
         "comp,comparar,binario,cmd"),
        
        ("find", "Red - Legacy", "Buscar texto en archivo",
         "find 'TEXTO' ARCHIVO",
         "find /i 'error' *.log",
         "find,buscar,texto,cmd"),
        
        ("sort", "Red - Legacy", "Ordenar líneas",
         "sort ARCHIVO",
         "dir | sort",
         "sort,ordenar,lineas,cmd"),
        
        ("uniq", "Red - Legacy", "Quitar duplicados (necesita tools)",
         "sort ARCHIVO | uniq",
         "sort /u ARCHIVO",
         "uniq,duplicados,ordenar,cmd"),
        
        ("wc", "Red - Legacy", "Contar líneas/palabras",
         "find /c /v '' ARCHIVO",
         "find /c 'TEXTO' ARCHIVO",
         "wc,contar,lineas,cmd"),
        
        ("head", "Red - Legacy", "Ver primeras líneas",
         "more +0 ARCHIVO",
         "powershell -Command 'Get-Content ARCHIVO -Head 10'",
         "head,primeras,lineas,cmd"),
        
        ("tail", "Red - Legacy", "Ver últimas líneas",
         "powershell -Command 'Get-Content ARCHIVO -Tail 10'",
         "type ARCHIVO | findstr /n '^' | findstr /c:'TOTAL_LINES'",
         "tail,ultimas,lineas,cmd"),
        
        ("cat", "Red - Legacy", "Ver archivo (alias de type)",
         "type ARCHIVO",
         "powershell Get-Content ARCHIVO",
         "cat,ver,archivo,cmd"),
        
        ("grep", "Red - Legacy", "Buscar con regex (necesita tools)",
         "findstr /r 'PATTERN' ARCHIVO",
         "powershell Select-String 'PATTERN' ARCHIVO",
         "grep,buscar,regex,cmd"),
        
        ("sed", "Red - Legacy", "Stream editor (necesita tools)",
         "powershell (Get-Content ARCHIVO) -replace 'OLD','NEW'",
         "powershell (Get-Content FILE) | ForEach-Object { $_ -replace 'A','B' }",
         "sed,reemplazar,stream,cmd"),
        
        ("awk", "Red - Legacy", "Procesamiento de texto (necesita tools)",
         "powershell Import-Csv ARCHIVO | Select-Object Columna",
         "powershell Get-Content ARCHIVO | ForEach-Object { $_.Split(',')[0] }",
         "awk,procesar,columnas,cmd"),
        
        ("curl", "Red - Legacy", "Transferencia de datos",
         "curl URL",
         "curl -X POST -d 'data' URL",
         "curl,http,transferencia,cmd"),
        
        ("wget", "Red - Legacy", "Descargar archivos",
         "wget URL",
         "powershell Invoke-WebRequest -Uri URL -OutFile ARCHIVO",
         "wget,descargar,http,cmd"),
        
        ("tar", "Red - Legacy", "Archivar/comprimir",
         "tar -cvf ARCHIVO.tar CARPETA",
         "tar -xvf ARCHIVO.tar",
         "tar,comprimir,archivar,cmd"),
        
        ("zip", "Red - Legacy", "Comprimir en ZIP",
         "powershell Compress-Archive -Path CARPETA -Destination ARCHIVO.zip",
         "7z a ARCHIVO.zip CARPETA",
         "zip,comprimir,archivo,cmd"),
        
        ("unzip", "Red - Legacy", "Extraer ZIP",
         "powershell Expand-Archive -Path ARCHIVO.zip -DestinationPath CARPETA",
         "7z x ARCHIVO.zip",
         "unzip,extraer,descomprimir,cmd"),
        
        ("7z", "Red - Legacy", "7-Zip compression",
         "7z a ARCHIVO.7z CARPETA",
         "7z x ARCHIVO.7z",
         "7z,comprimir,extraer,zip,cmd"),
        
        ("gzip", "Red - Legacy", "Comprimir con gzip",
         "gzip ARCHIVO",
         "gzip -d ARCHIVO.gz",
         "gzip,comprimir,descomprimir,cmd"),
        
        ("gunzip", "Red - Legacy", "Descomprimir gzip",
         "gunzip ARCHIVO.gz",
         "gzip -d ARCHIVO.gz",
         "gunzip,descomprimir,gzip,cmd"),
        
        ("openssl", "Red - Legacy", "OpenSSL toolkit",
         "openssl version",
         "openssl req -x509 -newkey rsa:4096",
         "openssl,ssl,certificados,cmd"),
        
        ("ssh", "Red - Legacy", "SSH client",
         "ssh USUARIO@HOST",
         "ssh -i KEY USUARIO@HOST",
         "ssh,remoto,seguro,cmd"),
        
        ("scp", "Red - Legacy", "SCP file transfer",
         "scp ARCHIVO USUARIO@HOST:RUTA",
         "scp -r CARPETA USUARIO@HOST:RUTA",
         "scp,transferencia,remoto,cmd"),
        
        ("rsync", "Red - Legacy", "Sincronización remota",
         "rsync -av ORIGEN DESTINO",
         "rsync -avz CARPETA USUARIO@HOST:RUTA",
         "rsync,sincronizar,remoto,cmd"),
        
        ("mount", "Red - Legacy", "Montar filesystem",
         "mount Z: \\SERVER\\SHARE",
         "mount \\Device\\SMB1 \\SERVER\\SHARE",
         "mount,montar,red,cmd"),
        
        ("umount", "Red - Legacy", "Desmontar filesystem",
         "net use Z: /delete",
         "powershell Dismount-DiskImage -ImagePath ARCHIVO.iso",
         "umount,desmontar,red,cmd"),
        
        ("diskpart", "Red - Legacy", "Disk Partitioning",
         "diskpart",
         "echo list volume | diskpart",
         "diskpart,particiones,discos,cmd"),
        
        ("format", "Red - Legacy", "Formatear disco",
         "format X: /fs:NTFS /q",
         "format D: /fs:FAT32 /q",
         "format,formatear,disco,cmd"),
        
        ("convert", "Red - Legacy", "Convertir a NTFS",
         "convert X: /fs:NTFS",
         "convert D: /fs:NTFS /v",
         "convert,ntfs,filesystem,cmd"),
        
        ("assign", "Red - Legacy", "Asignar letra de drive",
         "diskpart\nselect volume N\nassign letter=X",
         "diskpart\nselect volume 1\nassign letter=D",
         "assign,letra,drive,diskpart,cmd"),
        
        ("extend", "Red - Legacy", "Extender partición",
         "diskpart\nselect volume N\nextend",
         "diskpart\nselect volume 1\nextend size=10000",
         "extend,particion,diskpart,cmd"),
        
        ("shrink", "Red - Legacy", "Reducir partición",
         "diskpart\nselect volume N\nshrink desired=SIZE",
         "diskpart\nselect volume 1\nshrink desired=50000",
         "shrink,particion,diskpart,cmd"),
        
        ("create partition", "Red - Legacy", "Crear partición",
         "diskpart\ncreate partition primary",
         "diskpart\ncreate partition primary size=50000",
         "create,particion,diskpart,cmd"),
        
        ("delete partition", "Red - Legacy", "Eliminar partición",
         "diskpart\ndelete partition",
         "diskpart\nselect partition 1\ndelete partition",
         "delete,particion,diskpart,cmd"),
        
        ("clean", "Red - Legacy", "Limpiar disco (borra todo)",
         "diskpart\nselect disk N\nclean",
         "diskpart\nselect disk 0\nclean",
         "clean,disco,borrar,diskpart,cmd"),
        
        ("attributes disk", "Red - Legacy", "Ver/modificar atributos de disco",
         "diskpart\nattributes disk",
         "diskpart\nattributes disk clear readonly",
         "attributes,disco,diskpart,cmd"),
        
        ("list disk", "Red - Legacy", "Listar discos",
         "diskpart\nlist disk",
         "diskpart\nlist disk",
         "list,disco,diskpart,cmd"),
        
        ("list volume", "Red - Legacy", "Listar volúmenes",
         "diskpart\nlist volume",
         "diskpart\nlist volume",
         "list,volumen,diskpart,cmd"),
        
        ("list partition", "Red - Legacy", "Listar particiones",
         "diskpart\nlist partition",
         "diskpart\nselect disk 0\nlist partition",
         "list,particion,diskpart,cmd"),
        
        ("select disk", "Red - Legacy", "Seleccionar disco",
         "diskpart\nselect disk N",
         "diskpart\nselect disk 0",
         "select,disco,diskpart,cmd"),
        
        ("select volume", "Red - Legacy", "Seleccionar volumen",
         "diskpart\nselect volume N",
         "diskpart\nselect volume 1",
         "select,volumen,diskpart,cmd"),
        
        ("select partition", "Red - Legacy", "Seleccionar partición",
         "diskpart\nselect partition N",
         "diskpart\nselect disk 0\nselect partition 1",
         "select,particion,diskpart,cmd"),
        
        ("detail disk", "Red - Legacy", "Ver detalles de disco",
         "diskpart\ndetail disk",
         "diskpart\nselect disk 0\ndetail disk",
         "detail,disco,diskpart,cmd"),
        
        ("detail volume", "Red - Legacy", "Ver detalles de volumen",
         "diskpart\ndetail volume",
         "diskpart\nselect volume 1\ndetail volume",
         "detail,volumen,diskpart,cmd"),
        
        ("detail partition", "Red - Legacy", "Ver detalles de partición",
         "diskpart\ndetail partition",
         "diskpart\nselect partition 1\ndetail partition",
         "detail,particion,diskpart,cmd"),
        
        ("filesystems", "Red - Legacy", "Ver filesystems soportados",
         "diskpart\nfilesystems",
         "diskpart\nfilesystems",
         "filesystems,diskpart,formato,cmd"),
        
        ("active", "Red - Legacy", "Marcar partición como activa",
         "diskpart\nactive",
         "diskpart\nselect partition 1\nactive",
         "active,particion,boot,diskpart,cmd"),
        
        ("inactive", "Red - Legacy", "Marcar partición como inactiva",
         "diskpart\ninactive",
         "diskpart\nselect partition 1\ninactive",
         "inactive,particion,diskpart,cmd"),
        
        ("assign all", "Red - Legacy", "Asignar letras a todos",
         "diskpart\nassign all",
         "diskpart\nassign all",
         "assign,diskpart,letras,cmd"),
        
        ("remove", "Red - Legacy", "Quitar letra de drive",
         "diskpart\nremove letter=X",
         "diskpart\nselect volume 1\nremove letter=D",
         "remove,letra,diskpart,cmd"),
        
        ("automount", "Red - Legacy", "Configurar automount",
         "diskpart\nautomount",
         "diskpart\nautomount enable",
         "automount,diskpart,mount,cmd"),
        
        ("retain", "Red - Legacy", "Crear partición retain",
         "diskpart\nretain",
         "diskpart\nretain",
         "retain,particion,diskpart,cmd"),
        
        ("noerr", "Red - Legacy", "Continuar tras error",
         "diskpart\nnoerr",
         "diskpart\nnoerr",
         "noerr,error,diskpart,cmd"),
        
        ("script", "Red - Legacy", "Ejecutar script diskpart",
         "diskpart /s SCRIPT.txt",
         "echo list volume | diskpart",
         "script,diskpart,ejecutar,cmd"),
    ]
    cursor.execute("SELECT COUNT(*) FROM commands")
    if cursor.fetchone()[0] == 0:
        for cmd in comandos:
            cursor.execute('''
                INSERT INTO commands (name, category, description, command, example, tags)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', cmd)
        print(f"{Colors.GREEN}✓ {len(comandos)} comandos cargados{Colors.END}")
    
    conn.commit()
    conn.close()

def search_commands(query=None, category=None):
    """Buscar comandos"""
    conn = sqlite3.connect('commands.db')
    cursor = conn.cursor()
    
    if category:
        cursor.execute('''
            SELECT * FROM commands WHERE category = ? ORDER BY name
        ''', (category,))
    elif query:
        cursor.execute('''
            SELECT * FROM commands 
            WHERE name LIKE ? OR description LIKE ? OR tags LIKE ? OR command LIKE ?
            ORDER BY category, name
        ''', (f'%{query}%', f'%{query}%', f'%{query}%', f'%{query}%'))
    else:
        cursor.execute('SELECT * FROM commands ORDER BY category, name')
    
    results = cursor.fetchall()
    conn.close()
    return results

def get_categories():
    """Obtener categorías únicas"""
    conn = sqlite3.connect('commands.db')
    cursor = conn.cursor()
    cursor.execute('SELECT DISTINCT category FROM commands ORDER BY category')
    categories = [row[0] for row in cursor.fetchall()]
    conn.close()
    return categories

def print_command(cmd):
    """Imprimir un comando formateado"""
    id, name, category, description, command, example, tags, created = cmd
    
    print(f"\n{Colors.BOLD}{Colors.CYAN}┌─────────────────────────────────────────────────────────────{Colors.END}")
    print(f"{Colors.BOLD}{Colors.CYAN}│ {Colors.GREEN}{name}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.CYAN}├─────────────────────────────────────────────────────────────{Colors.END}")
    print(f"{Colors.CYAN}│ {Colors.WARNING}Categoría:{Colors.END} {category}")
    if description:
        print(f"{Colors.CYAN}│ {Colors.WARNING}Descripción:{Colors.END} {description}")
    print(f"{Colors.CYAN}│{Colors.END}")
    print(f"{Colors.CYAN}│ {Colors.BOLD}Comando:{Colors.END}")
    print(f"{Colors.CYAN}│ {Colors.GREEN}{command}{Colors.END}")
    if example:
        print(f"{Colors.CYAN}│{Colors.END}")
        print(f"{Colors.CYAN}│ {Colors.BOLD}Ejemplo:{Colors.END}")
        print(f"{Colors.CYAN}│ {Colors.GREEN}{example}{Colors.END}")
    if tags:
        print(f"{Colors.CYAN}│{Colors.END}")
        print(f"{Colors.CYAN}│ {Colors.BLUE}Tags: {tags}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.CYAN}└─────────────────────────────────────────────────────────────{Colors.END}\n")

def copy_to_clipboard(text):
    """Copiar texto al portapapeles (Windows/Linux/Mac)"""
    try:
        # Windows
        import subprocess
        subprocess.run(['clip'], input=text.encode(), check=True, shell=True)
        return True
    except:
        try:
            # Linux
            subprocess.run(['xclip', '-selection', 'clipboard'], input=text.encode(), check=True)
            return True
        except:
            try:
                # Mac
                subprocess.run(['pbcopy'], input=text.encode(), check=True)
                return True
            except:
                return False

def main_menu():
    """Menú principal"""
    init_db()
    
    while True:
        os.system('cls' if os.name == 'nt' else 'clear')
        
        print(f"""
{Colors.BOLD}{Colors.HEADER}
╔═══════════════════════════════════════════════════════════════╗
║        📚 BIBLIOTECA DE COMANDOS POWERSHELL - IT              ║
╚═══════════════════════════════════════════════════════════════╝{Colors.END}

{Colors.CYAN}Opciones:{Colors.END}
{Colors.GREEN}  1{Colors.END}. Ver todas las categorías
{Colors.GREEN}  2{Colors.END}. Buscar por texto
{Colors.GREEN}  3{Colors.END}. Ver todos los comandos
{Colors.GREEN}  0{Colors.END}. Salir
        """)
        
        choice = input(f"{Colors.BOLD}Seleccioná una opción: {Colors.END}").strip()
        
        if choice == '1':
            show_categories()
        elif choice == '2':
            search_by_text()
        elif choice == '3':
            show_all_commands()
        elif choice == '0':
            print(f"\n{Colors.GREEN}¡Hasta luego!{Colors.END}")
            break
        else:
            input(f"{Colors.RED}Opción inválida. Presioná Enter...{Colors.END}")

def show_categories():
    """Mostrar categorías"""
    categories = get_categories()
    
    while True:
        os.system('cls' if os.name == 'nt' else 'clear')
        print(f"\n{Colors.BOLD}{Colors.HEADER}📁 CATEGORÍAS{Colors.END}\n")
        
        for i, cat in enumerate(categories, 1):
            print(f"{Colors.GREEN}  {i}{Colors.END}. {cat}")
        print(f"{Colors.GREEN}  0{Colors.END}. Volver")
        
        choice = input(f"\n{Colors.BOLD}Seleccioná una categoría: {Colors.END}").strip()
        
        if choice == '0':
            break
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(categories):
                show_commands_by_category(categories[idx])
        except ValueError:
            pass

def show_commands_by_category(category):
    """Mostrar comandos de una categoría"""
    commands = search_commands(category=category)
    
    current_idx = 0
    while True:
        os.system('cls' if os.name == 'nt' else 'clear')
        print(f"\n{Colors.BOLD}{Colors.HEADER}📂 {category.upper()}{Colors.END}")
        print(f"{Colors.BLUE}Mostrando {len(commands)} comandos{Colors.END}\n")
        
        # Mostrar lista
        for i, cmd in enumerate(commands, 1):
            marker = f"{Colors.GREEN}►{Colors.END}" if i-1 == current_idx else " "
            print(f"{marker} {i}. {cmd[1]}")
        
        print(f"\n{Colors.CYAN}Comandos: [número] ver | [c] copiar | [←/→] navegar | [q] salir{Colors.END}")
        
        choice = input(f"\n{Colors.BOLD}Opción: {Colors.END}").strip().lower()
        
        if choice == 'q':
            break
        elif choice == 'c':
            # Copiar comando actual
            if copy_to_clipboard(commands[current_idx][4]):
                print(f"{Colors.GREEN}✓ Comando copiado al portapapeles{Colors.END}")
            else:
                print(f"{Colors.WARNING}⚠ No se pudo copiar automáticamente{Colors.END}")
                print(f"{Colors.CYAN}Comando: {commands[current_idx][4]}{Colors.END}")
            input("Presioná Enter...")
        elif choice == '':
            current_idx = (current_idx + 1) % len(commands)
        elif choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(commands):
                print_command(commands[idx])
                input("Presioná Enter para continuar...")
                current_idx = idx

def search_by_text():
    """Buscar por texto"""
    os.system('cls' if os.name == 'nt' else 'clear')
    print(f"\n{Colors.BOLD}{Colors.HEADER}🔍 BÚSQUEDA POR TEXTO{Colors.END}\n")
    
    query = input(f"{Colors.CYAN}Ingresá palabra clave (nombre, descripción, tags): {Colors.END}").strip()
    
    if not query:
        return
    
    commands = search_commands(query=query)
    
    if not commands:
        print(f"{Colors.RED}No se encontraron comandos con '{query}'{Colors.END}")
        input("Presioná Enter...")
        return
    
    print(f"\n{Colors.GREEN}Se encontraron {len(commands)} comandos:{Colors.END}\n")
    
    current_idx = 0
    while True:
        os.system('cls' if os.name == 'nt' else 'clear')
        print(f"\n{Colors.BOLD}{Colors.HEADER}🔍 Resultados para '{query}'{Colors.END}")
        print(f"{Colors.BLUE}{len(commands)} comandos encontrados{Colors.END}\n")
        
        for i, cmd in enumerate(commands, 1):
            marker = f"{Colors.GREEN}►{Colors.END}" if i-1 == current_idx else " "
            print(f"{marker} {i}. [{cmd[2]}] {cmd[1]}")
        
        print(f"\n{Colors.CYAN}[número] ver | [c] copiar | [q] salir{Colors.END}")
        
        choice = input(f"\n{Colors.BOLD}Opción: {Colors.END}").strip().lower()
        
        if choice == 'q':
            break
        elif choice == 'c':
            if copy_to_clipboard(commands[current_idx][4]):
                print(f"{Colors.GREEN}✓ Comando copiado{Colors.END}")
            else:
                print(f"{Colors.CYAN}{commands[current_idx][4]}{Colors.END}")
            input("Presioná Enter...")
        elif choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(commands):
                print_command(commands[idx])
                input("Presioná Enter...")
                current_idx = idx

def show_all_commands():
    """Mostrar todos los comandos"""
    commands = search_commands()
    
    current_idx = 0
    while True:
        os.system('cls' if os.name == 'nt' else 'clear')
        print(f"\n{Colors.BOLD}{Colors.HEADER}📋 TODOS LOS COMANDOS{Colors.END}")
        print(f"{Colors.BLUE}Total: {len(commands)} comandos{Colors.END}\n")
        
        # Mostrar de 10 en 10
        start = max(0, current_idx - 5)
        end = min(len(commands), start + 10)
        
        for i in range(start, end):
            marker = f"{Colors.GREEN}►{Colors.END}" if i == current_idx else " "
            cmd = commands[i]
            print(f"{marker} {i+1}. [{cmd[2]}] {cmd[1]}")
        
        print(f"\n{Colors.CYAN}[número] ver | [c] copiar | [←/→] navegar | [q] salir{Colors.END}")
        
        choice = input(f"\n{Colors.BOLD}Opción: {Colors.END}").strip().lower()
        
        if choice == 'q':
            break
        elif choice == 'c':
            if copy_to_clipboard(commands[current_idx][4]):
                print(f"{Colors.GREEN}✓ Comando copiado{Colors.END}")
            else:
                print(f"{Colors.CYAN}{commands[current_idx][4]}{Colors.END}")
            input("Presioná Enter...")
        elif choice == '':
            current_idx = (current_idx + 1) % len(commands)
        elif choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(commands):
                print_command(commands[idx])
                input("Presioná Enter...")
                current_idx = idx

if __name__ == '__main__':
    try:
        main_menu()
    except KeyboardInterrupt:
        print(f"\n\n{Colors.GREEN}¡Hasta luego!{Colors.END}")
        sys.exit(0)
