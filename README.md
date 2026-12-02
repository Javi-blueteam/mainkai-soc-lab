# Mainkai Logistik — Home SOC Lab

I am building, attacking and defending the network of a fictional company, and documenting every step as a SOC analyst would. Each sprint explores a different specialty (detection engineering, DFIR, threat intelligence) to find where I want to go deeper.

<img src="docs/lab-architecture.png" alt="Lab architecture" width="800">

## The company
Mainkai Logistik is a fictional 10-person freight forwarder in Frankfurt. The lab rebuilds
its office IT backbone — a Windows domain with a domain controller and workstations —
where most real attacks on companies begin.

## Progress

| Sprint | Theme | Status | Write-up |
| --- | --- | --- | --- |
| 1 | Windows domain, Active Directory and logging | ✅ Done | [Sprint 1](sprints/sprint-01.md) |
| 2 | Elastic SIEM and EDR | 🔄 Next | — |
| 3 | Network monitoring and first detections | ⏳ Planned | — |

## Investigations
- [MK-001](tickets/MK-001.md): Local admin backdoor and scheduled-task persistence on WS01

## Tools
- [`failed_logins.py`](scripts/failed_logins.py): top users and source IPs from failed-logon exports, with alert levels
- [`Get-FailedLogons.ps1`](scripts/Get-FailedLogons.ps1): extracts failed logons (4625) from the Windows Security log

## Stack
Proxmox · Windows Server 2022 · Windows 11 · Active Directory · Group Policy · Sysmon ·
PowerShell · Python · Elastic (from Sprint 2) · MITRE ATT&CK

## Repository layout
- `sprints/`: write-ups and build logs per sprint
- `tickets/`: investigation tickets
- `scripts/`: tools, with sample data
- `docs/`: diagrams and screenshots

## About me
I'm Javi. I got into security through certifications and working for a cryptocurrency custodian where security takes a central role. Six months of shadowing a SOC analyst showed me what real investigations look like: taking one suspicious event and following it until the full story is clear. I'm also interested in the preventive side: hardening endpoints and networks. If this resonates with you, follow my journey on [LinkedIn](https://www.linkedin.com/in/javier-del-castillo-s1) where I ocasionally post updates.
