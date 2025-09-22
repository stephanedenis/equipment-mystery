#!/usr/bin/env python3
"""
Mystery Device Monitor - Surveillance Continue
==============================================

Appareil: Inconnu @ 192.168.0.104
Objectif: Surveillance comportementale et détection de changements
Méthode: Ping monitoring + détection de nouveaux services
"""

import subprocess
import time
import json
from datetime import datetime
from pathlib import Path

class MysteryDeviceMonitor:
    """Surveillance du dispositif mystère"""
    
    def __init__(self):
        self.device_ip = "192.168.0.104"
        self.device_name = "mystery-device"
        self.log_file = Path(__file__).parent.parent.parent / "logs" / "mystery-monitor.log"
        self.status_file = Path(__file__).parent.parent.parent / "logs" / "mystery-status.json"
        
        # Créer le dossier de logs
        self.log_file.parent.mkdir(exist_ok=True)
        
        # Ports à surveiller périodiquement
        self.common_ports = [22, 23, 25, 53, 80, 110, 135, 139, 443, 445, 993, 995]
        
        # Statistiques de monitoring
        self.stats = {
            'start_time': datetime.now().isoformat(),
            'ping_count': 0,
            'ping_success': 0,
            'port_scans': 0,
            'services_detected': [],
            'last_response': None,
            'status_changes': []
        }
    
    def log_message(self, message):
        """Logger un message avec timestamp"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {message}"
        print(log_entry)
        
        with open(self.log_file, 'a') as f:
            f.write(log_entry + "\n")
    
    def ping_device(self):
        """Tester la connectivité du dispositif"""
        try:
            result = subprocess.run([
                'ping', '-c', '1', '-W', '2', self.device_ip
            ], capture_output=True, text=True, timeout=5)
            
            self.stats['ping_count'] += 1
            
            if result.returncode == 0:
                self.stats['ping_success'] += 1
                self.stats['last_response'] = datetime.now().isoformat()
                
                # Extraire le temps de réponse
                if "time=" in result.stdout:
                    time_part = result.stdout.split("time=")[1].split()[0]
                    response_time = float(time_part.replace("ms", ""))
                    return True, response_time
                
                return True, None
            else:
                return False, None
                
        except Exception as e:
            self.log_message(f"❌ Ping error: {e}")
            return False, None
    
    def scan_ports(self):
        """Scanner les ports communs pour détecter de nouveaux services"""
        try:
            open_ports = []
            
            for port in self.common_ports:
                try:
                    result = subprocess.run([
                        'nc', '-z', '-w', '1', self.device_ip, str(port)
                    ], capture_output=True, timeout=2)
                    
                    if result.returncode == 0:
                        open_ports.append(port)
                        
                except subprocess.TimeoutExpired:
                    pass
                except Exception:
                    pass
            
            self.stats['port_scans'] += 1
            
            # Détecter de nouveaux services
            new_services = []
            for port in open_ports:
                if port not in self.stats['services_detected']:
                    new_services.append(port)
                    self.stats['services_detected'].append(port)
            
            return open_ports, new_services
            
        except Exception as e:
            self.log_message(f"❌ Port scan error: {e}")
            return [], []
    
    def detect_status_change(self, current_status):
        """Détecter les changements de statut"""
        
        if not self.stats['status_changes']:
            # Premier status
            self.stats['status_changes'].append({
                'timestamp': datetime.now().isoformat(),
                'status': current_status,
                'change': 'initial_detection'
            })
            return True
        
        last_status = self.stats['status_changes'][-1]['status']
        
        if current_status != last_status:
            self.stats['status_changes'].append({
                'timestamp': datetime.now().isoformat(),
                'status': current_status,
                'change': f"{last_status} -> {current_status}"
            })
            return True
        
        return False
    
    def save_status(self):
        """Sauvegarder le statut actuel"""
        try:
            with open(self.status_file, 'w') as f:
                json.dump(self.stats, f, indent=2)
        except Exception as e:
            self.log_message(f"❌ Status save error: {e}")
    
    def monitor_device(self, duration_minutes=5):
        """Surveiller le dispositif pendant une durée donnée"""
        
        self.log_message(f"🔍 Starting mystery device monitoring ({duration_minutes} min)")
        self.log_message(f"📡 Target: {self.device_ip} ({self.device_name})")
        
        start_time = time.time()
        end_time = start_time + (duration_minutes * 60)
        
        ping_interval = 30  # Ping toutes les 30 secondes
        port_scan_interval = 120  # Scan des ports toutes les 2 minutes
        
        last_ping = 0
        last_port_scan = 0
        
        while time.time() < end_time:
            current_time = time.time()
            
            # Test de ping
            if current_time - last_ping >= ping_interval:
                is_online, response_time = self.ping_device()
                
                if is_online:
                    if response_time:
                        self.log_message(f"✅ Device online - Response: {response_time}ms")
                    else:
                        self.log_message(f"✅ Device online")
                    
                    current_status = "online"
                else:
                    self.log_message(f"❌ Device offline")
                    current_status = "offline"
                
                # Détecter les changements de statut
                if self.detect_status_change(current_status):
                    self.log_message(f"🔄 Status change detected: {current_status}")
                
                last_ping = current_time
            
            # Scan des ports
            if current_time - last_port_scan >= port_scan_interval:
                if is_online:  # Seulement si le device est online
                    open_ports, new_services = self.scan_ports()
                    
                    if open_ports:
                        self.log_message(f"🔓 Open ports detected: {open_ports}")
                    else:
                        self.log_message(f"🔒 No open ports detected")
                    
                    if new_services:
                        self.log_message(f"🆕 New services discovered: {new_services}")
                
                last_port_scan = current_time
            
            # Sauvegarder le statut
            self.save_status()
            
            # Attendre avant la prochaine itération
            time.sleep(5)
        
        # Rapport final
        self.generate_monitoring_report()
    
    def generate_monitoring_report(self):
        """Générer un rapport de monitoring"""
        
        uptime_percentage = (self.stats['ping_success'] / self.stats['ping_count']) * 100 if self.stats['ping_count'] > 0 else 0
        
        self.log_message(f"📊 MONITORING REPORT")
        self.log_message(f"=" * 20)
        self.log_message(f"📈 Ping tests: {self.stats['ping_count']}")
        self.log_message(f"✅ Successful pings: {self.stats['ping_success']}")
        self.log_message(f"📊 Uptime: {uptime_percentage:.1f}%")
        self.log_message(f"🔍 Port scans: {self.stats['port_scans']}")
        self.log_message(f"🔓 Services detected: {len(self.stats['services_detected'])}")
        
        if self.stats['services_detected']:
            self.log_message(f"   Ports: {self.stats['services_detected']}")
        
        self.log_message(f"🔄 Status changes: {len(self.stats['status_changes'])}")
        
        if self.stats['last_response']:
            self.log_message(f"🕐 Last response: {self.stats['last_response']}")

def main():
    """Démarrer le monitoring du dispositif mystère"""
    
    monitor = MysteryDeviceMonitor()
    
    try:
        # Monitoring de 5 minutes par défaut
        monitor.monitor_device(duration_minutes=2)  # 2 min pour test rapide
        
    except KeyboardInterrupt:
        monitor.log_message("🛑 Monitoring stopped by user")
        monitor.generate_monitoring_report()
    except Exception as e:
        monitor.log_message(f"❌ Monitoring error: {e}")
        monitor.generate_monitoring_report()

if __name__ == "__main__":
    main()