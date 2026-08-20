from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class HostProfile(BaseModel):
    hostname: str
    ip_address: str
    subnet: str
    role: str
    os: str
    users: List[str]
    services: List[Dict[str, Any]]
    firewall_rules: List[str]

class NetworkSubnet(BaseModel):
    name: str
    cidr: str
    description: str

class CyberRangeTopology(BaseModel):
    subnets: List[NetworkSubnet]
    hosts: Dict[str, HostProfile]
    external_internet_ip: str = "203.0.113.10"  # Simulated Internet Attacker IP

def build_default_topology() -> CyberRangeTopology:
    subnets = [
        NetworkSubnet(name="DMZ / Core Services", cidr="10.0.1.0/24", description="Web servers, Auth, Database, Jump Host, SIEM"),
        NetworkSubnet(name="Workstations", cidr="10.0.2.0/24", description="Enterprise user desktop workstations"),
        NetworkSubnet(name="External Internet", cidr="203.0.113.0/24", description="Simulated untrusted external network")
    ]

    hosts = {
        "web-server-01": HostProfile(
            hostname="web-server-01",
            ip_address="10.0.1.10",
            subnet="10.0.1.0/24",
            role="Public Web Gateway",
            os="Ubuntu 22.04 LTS",
            users=["www-data", "ubuntu", "admin"],
            services=[
                {"name": "nginx", "port": 80, "protocol": "TCP"},
                {"name": "https", "port": 443, "protocol": "TCP"},
                {"name": "ssh", "port": 22, "protocol": "TCP"}
            ],
            firewall_rules=["ALLOW IN TCP 80/443 FROM ANY", "ALLOW IN TCP 22 FROM 10.0.1.5"]
        ),
        "auth-server-01": HostProfile(
            hostname="auth-server-01",
            ip_address="10.0.1.20",
            subnet="10.0.1.0/24",
            role="Active Directory Domain Controller / Kerberos",
            os="Windows Server 2022",
            users=["SYSTEM", "Administrator", "j.doe", "a.smith", "svc_backup"],
            services=[
                {"name": "kerberos", "port": 88, "protocol": "UDP/TCP"},
                {"name": "ldap", "port": 389, "protocol": "TCP"},
                {"name": "smb", "port": 445, "protocol": "TCP"},
                {"name": "winrm", "port": 5985, "protocol": "TCP"}
            ],
            firewall_rules=["ALLOW IN TCP/UDP 88 FROM 10.0.0.0/16", "ALLOW IN TCP 445 FROM 10.0.0.0/16"]
        ),
        "db-server-01": HostProfile(
            hostname="db-server-01",
            ip_address="10.0.1.30",
            subnet="10.0.1.0/24",
            role="Enterprise PostgreSQL Database Server",
            os="Debian 12",
            users=["postgres", "db_admin", "app_user"],
            services=[
                {"name": "postgresql", "port": 5432, "protocol": "TCP"},
                {"name": "ssh", "port": 22, "protocol": "TCP"}
            ],
            firewall_rules=["ALLOW IN TCP 5432 FROM 10.0.1.10", "ALLOW IN TCP 22 FROM 10.0.1.5"]
        ),
        "workstation-01": HostProfile(
            hostname="workstation-01",
            ip_address="10.0.2.50",
            subnet="10.0.2.0/24",
            role="Finance Analyst Desktop",
            os="Windows 11 Enterprise",
            users=["j.doe", "LOCAL_ADMIN"],
            services=[
                {"name": "rdp", "port": 3389, "protocol": "TCP"},
                {"name": "rpc", "port": 135, "protocol": "TCP"}
            ],
            firewall_rules=["ALLOW OUT TCP ANY TO 10.0.1.0/24"]
        ),
        "workstation-02": HostProfile(
            hostname="workstation-02",
            ip_address="10.0.2.51",
            subnet="10.0.2.0/24",
            role="IT Support Workstation",
            os="Windows 11 Enterprise",
            users=["a.smith", "LOCAL_ADMIN"],
            services=[
                {"name": "rdp", "port": 3389, "protocol": "TCP"},
                {"name": "ssh", "port": 22, "protocol": "TCP"}
            ],
            firewall_rules=["ALLOW OUT TCP ANY TO 10.0.1.0/24"]
        ),
        "jump-host-01": HostProfile(
            hostname="jump-host-01",
            ip_address="10.0.1.5",
            subnet="10.0.1.0/24",
            role="Bastion Administration Host",
            os="Ubuntu 22.04 LTS",
            users=["sysadmin", "secops"],
            services=[
                {"name": "ssh", "port": 22, "protocol": "TCP"}
            ],
            firewall_rules=["ALLOW IN TCP 22 FROM 10.0.2.0/24", "ALLOW OUT TCP 22 TO 10.0.1.0/24"]
        ),
        "siem-server": HostProfile(
            hostname="siem-server",
            ip_address="10.0.1.100",
            subnet="10.0.1.0/24",
            role="Central Syslog & SIEM Ingestion Server",
            os="Rocky Linux 9",
            users=["syslog", "siem_admin"],
            services=[
                {"name": "syslog", "port": 514, "protocol": "UDP/TCP"},
                {"name": "api", "port": 8443, "protocol": "TCP"}
            ],
            firewall_rules=["ALLOW IN UDP/TCP 514 FROM 10.0.0.0/16"]
        )
    }

    return CyberRangeTopology(subnets=subnets, hosts=hosts)

range_topology = build_default_topology()
