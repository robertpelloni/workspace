# RESET_WORKSPACE.ps1 - surgical dev-process reset (rewritten 2026-12-08).
# The .bat at the workspace root launches THIS file. Logic lives here (not
# inline in the .bat) so it is testable via -File without shell interpolation
# hazards (bash munges $_ in double-quoted strings - found while verifying).
#
# WHY THE REWRITE: the old .bat was a blanket taskkill of node.exe, bash.exe,
# git.exe, pwsh.exe, WindowsTerminal.exe, conhost.exe, cmd.exe - every dev
# process on the machine. One run killed the agent runtime itself, both QA
# scheduled tasks (TenantZero-Soak / QA-Fixture-Nightly) mid-flight, any
# in-flight git push (the zero-loss discipline's worst case), and the
# HyperNexus kernel. pkill-self-match at machine scale.
#
# NOW: only processes whose command line references the workspace tree are
# candidates; infrastructure (git/bash/pwsh/terminals/agent hosts) is NEVER
# touched even on match. Dry-run lists; -Reset kills.
#
#   powershell -File RESET_WORKSPACE.ps1          # dry-run (list only)
#   powershell -File RESET_WORKSPACE.ps1 -Reset  # kill the listed processes

param([switch]$Reset)

$ws = 'C:\Users\hyper\workspace'
$infra = @(
	'git.exe', 'bash.exe', 'pwsh.exe', 'powershell.exe',
	'WindowsTerminal.exe', 'conhost.exe', 'OpenConsole.exe', 'cmd.exe',
	'Tabby.exe',
	# Services whose death is SILENTLY catastrophic for the fleet: the
	# HyperNexus kernel holds L2 memory + the MCP bridge (a dead kernel
	# re-wedges every lane's memory writes - proven 2026-12-08), and the
	# tormentnexus host carries it. They match the workspace filter (they
	# run FROM the workspace) but are infrastructure, not dev servers.
	'hypernexus.exe', 'tormentnexus.exe'
)

Write-Host ""
Write-Host "=== Workspace process reset (surgical) ==="
Write-Host "Workspace root: $ws"
Write-Host ""

if ($Reset) {
	Write-Host "[!] RESET mode - killing workspace dev processes."
} else {
	Write-Host "[i] DRY-RUN: listing only. Use -Reset to actually kill."
}
Write-Host ""

$all = Get-CimInstance Win32_Process |
	Where-Object { $_.CommandLine -and $_.CommandLine -like ('*' + $ws + '*') }
$targets = @($all | Where-Object { $infra -notcontains $_.Name })

if ($targets.Count -eq 0) {
	Write-Host "[i] No workspace dev-server processes found."
} else {
	foreach ($p in $targets) {
		$short = $p.CommandLine.Substring(0, [Math]::Min(90, $p.CommandLine.Length))
		Write-Host ("  {0,6}  {1}  {2}" -f $p.ProcessId, $p.Name, $short)
	}
	if ($Reset) {
		foreach ($p in $targets) {
			Write-Host ("  killing {0} ({1})" -f $p.ProcessId, $p.Name)
			Stop-Process -Id $p.ProcessId -Force -ErrorAction SilentlyContinue
		}
	} else {
		Write-Host ""
		Write-Host "[i] Dry-run complete. Nothing killed. Use -Reset to proceed."
	}
}

Write-Host ""
Write-Host "=== done ==="
