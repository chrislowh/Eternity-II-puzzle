# Dot-source this (". $PSScriptRoot\keepawake.ps1") to stop Windows going to idle sleep or Modern Standby
# while the calling script runs. Run 20261223-034018 was paused by standby after 264 s;
# this prevents that for unattended hunts and races.
# It does not override closing the lid or pressing the power button.
if (-not ('E2.Power' -as [type])) {
    Add-Type -Namespace E2 -Name Power -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint esFlags);'
}
function Enable-KeepAwake { [void][E2.Power]::SetThreadExecutionState([uint32]'0x80000001') }   # ES_CONTINUOUS | ES_SYSTEM_REQUIRED
function Disable-KeepAwake { [void][E2.Power]::SetThreadExecutionState([uint32]'0x80000000') }  # ES_CONTINUOUS
