#!/usr/bin/env python3
"""
Deep Scan Script
===============

Extended scanning of mystery device
"""

import socket
import subprocess
import json
from datetime import datetime
from pathlib import Path

class DeepScanner:
    def __init__(self):
        self.device_ip = "192.168.0.104"
        self.logs_dir = Path(__file__).parent.parent.parent / "logs"
        self.logs_dir.mkdir(exist_ok=True)
    
    def extended_port_scan(self, start_port=1, end_port=1000):
        """Scan étendu de ports"""
        print(f"🔍 Scanning ports {start_port}-{end_port} on {self.device_ip}...")
        
        open_ports = []
        
        for port in range(start_port, end_port + 1):
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(0.1)
                result = sock.connect_ex((self.device_ip, port))
                sock.close()
                
                if result == 0:
                    open_ports.append(port)
                    print(f"  📡 Port {port} open")
                    
            except:
                continue
        
        return open_ports
    
    def service_discovery(self):
        """Tentative de découverte de services"""
        discoveries = []
        
        # Test mDNS/Bonjour
        try:
            result = subprocess.run(['avahi-browse', '-t', '-r', '_services._dns-sd._udp'],
                                  capture_output=True, text=True, timeout=5)
            if self.device_ip in result.stdout:
                discoveries.append('mDNS_service')
        except:
            pass
        
        # Test UPnP
        try:
            result = subprocess.run(['nmap', '-sU', '-p', '1900', self.device_ip],
                                  capture_output=True, text=True, timeout=10)
            if 'open' in result.stdout:
                discoveries.append('UPnP')
        except:
            pass
        
        return discoveries
    
    def generate_scan_report(self):
        """Générer rapport de scan approfondi"""
        
        print("🕵️ DEEP SCAN REPORT")
        print("=" * 25)
        
        # Scan de ports étendu  
        open_ports = self.extended_port_scan(1, 1000)
        
        # Découverte de services
        services = self.service_discovery()
        
        # MAC address via ARP
        mac_address = None
        try:
            result = subprocess.run(['arp', self.device_ip], capture_output=True, text=True)
            if 'no entry' not in result.stdout.lower():
                parts = result.stdout.split()
                for part in parts:
                    if ':' in part and len(part) == 17:
                        mac_address = part
                        break
        except:
            pass
        
        report = {
            'timestamp': datetime.now().isoformat(),
            'device_ip': self.device_ip,
            'open_ports': open_ports,
            'services_discovered': services,
            'mac_address': mac_address,
            'scan_range': '1-1000'
        }
        
        # Sauvegarde
        log_file = self.logs_dir / f"deep_scan_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(log_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        # Affichage
        print(f"Device IP: {self.device_ip}")
        print(f"Open ports: {len(open_ports)} found")
        if open_ports:
            print(f"  Ports: {', '.join(map(str, open_ports))}")
        print(f"Services: {len(services)} discovered")
        if services:
            print(f"  Services: {', '.join(services)}")
        if mac_address:
            print(f"MAC Address: {mac_address}")
        
        print(f"Report saved: {log_file}")
        
        return report

def main():
    scanner = DeepScanner()
    scanner.generate_scan_report()

if __name__ == "__main__":
    main()
