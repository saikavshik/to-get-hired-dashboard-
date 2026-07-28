while ($true) {
    Start-Sleep -Seconds 300
    Write-Output 'AGENT_LOOP_WAKE_proofpoint_gmail {"prompt":"Check Gmail inbox at mail.google.com for Proofpoint application confirmation email to vsaikavshik2004@gmail.com. Search for subject containing Proofpoint or Workday or application received. If found, report subject, sender, and timestamp. If not found, report still waiting."}'
}
