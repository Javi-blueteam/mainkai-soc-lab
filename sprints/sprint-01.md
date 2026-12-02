# Sprint 1: Windows Domain and Active Directory

*Mainkai Logistik home SOC lab · 12–30 November 2026*

## Goal

Sprint 1 built the foundation of a realistic company network to defend: a Windows domain with a domain controller and a workstation, configured to log the events a SOC uses. The goal was to understand Windows security telemetry: what gets logged, where, and why. I then used it for a first hands-on investigation. Most corporate attacks run through Windows and Active Directory, and a SOC can only detect what is logged. That's why this groundwork came before the SIEM.

## What I built

The lab runs on a single Proxmox server (Intel i5, 16 GB RAM) in my home. The lab machines sit on their own virtual network (`10.10.10.0/24`) with no physical connection to my home network. The Proxmox host acts as the router: it gives the lab internet access through NAT and blocks all traffic from the lab towards my home network, except to my workstation, from which I manage the lab over RDP and SSH.

![Lab architecture](../docs/lab-architecture.png)

| Machine | Role | OS |
| --- | --- | --- |
| DC01 | Domain controller (AD, DNS) | Windows Server 2022 | 10.10.10.10 |
| WS01 | Employee workstation | Windows 11 Enterprise | 10.10.10.20 |
| ELK01 | Future SIEM (Elastic, Sprint 2) | Ubuntu Server 24.04 | 10.10.10.30 |

Every VM build step is saved as a snapshot

## Logging setup

### Group Policy: MK-Audit-Logging

| Setting | Why it matters | Event IDs it enables |
| --- | --- | --- |
| Audit Process Creation + command line | See every program started, and how | 4688 |
| Audit Logon (Success, Failure) | Who logged on where, and failed attempts | 4624, 4625 |
| Kerberos Authentication / Service Ticket | Domain logons and service access | 4768, 4769 |
| User Account / Security Group Management | Account creation, group changes (e.g. Domain Admins) | 4720, 4728, 4732 |
| PowerShell Script Block Logging | Records the actual PowerShell code run | 4104 |
| Other Object Access Events | Scheduled task creation (persistence) | 4698 |
| PowerShell Module Logging | Records each command and its parameters | 4103 |
| Security log size 256 MB | Keeps evidence longer before overwriting | — |

<details>
<summary>GPO report excerpt (click to expand)</summary>

<img src="../docs/MK-Audit-Logging_Report.png" alt="GPO report excerpt" width="700">

</details>

### Sysmon

Sysmon (System Monitor) records detailed activity that the Windows Security log doesn't capture. I installed it on both machines with the same community configuration, **sysmon-modular** by Olaf Hartong (`sysmonconfig.xml`, verified against the SHA-256 hash published with the release):

| Machine | Installation |
| --- | --- |
| WS01 | Built-in Sysmon, a Windows 11 optional feature since 2026 (`Enable-WindowsOptionalFeature -Online -FeatureName Sysmon`) |
| DC01 | Standalone Sysinternals Sysmon (`Sysmon64.exe`), as the built-in version isn't available on Server 2022 |

Both log to `Microsoft-Windows-Sysmon/Operational`. I generated test activity and verified these event types:

| Sysmon event | What it records | Security log equivalent |
| --- | --- | --- |
| 1 — Process create | Process with hashes, full command line, parent process and its command line | 4688 (no hashes, less parent detail) |
| 3 — Network connection | Which process connected to which IP and port | none |
| 11 — File create | Files written to disk | none by default |
| 13 — Registry value set | Registry changes, e.g. persistence keys | none by default |
| 22 — DNS query | Which process looked up which domain | none |

In MK-1, Sysmon event 1 was the key source: filtering by the session's Logon ID reconstructed every command the attacker ran.

## Five things I learned

1. Never exclude what you haven't identified: an account I almost filtered out as noise was the actor of my incident.
2. Writting code like the textbook is easy to read, but its inefficient. A code review after validating basic functionality can serve to tighten and optimize.
3. Whoever decides records the event. That's why in every SOC, logs from both DCs and workstations are needed.
4. Querying in Powershell is much more powerful than Event Viewer. Making a script out of those queries is the next logical step.
5. Investigations advance by using one detail from an event and finding related events in other sources.

## First investigation: MK-1

Felix Richter (IT) reported an unknown local administrator account  (_support.it_) on WS01 around 12:20 CET. The logs showed that the domain admin account _felix.adm_ had logged on via RDP (4624, type 10) and, from a single PowerShell session, created the account (4720), added it to the local Administrators group (4732), ran an encoded PowerShell command, and created a scheduled task running as SYSTEM at every logon (4698). Verdict: true positive with two persistence mechanisms; compromise of felix.adm suspected. The task's payload was benign, but the mechanism allows the attacker to replace it at any time.

Full ticket: [MK-001](../tickets/MK-001.md)

## Problems and fixes

| Problem | Cause | Fix |
| --- | --- | --- |
| Pinging DC01 from the PC timed out | Windows Firewall blocks incoming ICMP by default | added an allow rule |
| `New-ADUser` failed on password complexity but left a disabled account behind | Password complexity policy | set the password and enabled it with `Set-ADAccountPassword` and `Enable-ADAccount` |
| Audit settings showed “No Auditing” despite the GPO being applied | The GPO lacked the _Audit Policy Configuration_ extension | re-saving one audit setting, verified with `gpresult /h` and `auditpol` |
| Account lockout not taking effect | Set in MK-Audit-Logging, but Default Domain Policy (threshold 0) wins by link order | Moved the lockout settings into the Default Domain Policy |
| Query outputs a wall of text in command line | "Format-List … Message" returns the full human-readable description | extracted only the needed fields into a table |

Full chronological build log: [Build log](../sprints/sprint-01-build-log.md)

## Next sprint

Sprint 2 aims to integrate the SIEM: an Elastic Stack on ELK01 with Fleet and Elastic Defend, collecting the Windows and Sysmon logs from DC01 and WS01. The goal is to repeat investigations like MK-1 much faster than before, with queries in KQL/EQL and the first detection rules.