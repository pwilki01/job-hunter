# Registers the Job Hunter scheduled jobs with the OpenClaw Gateway.
# Safe to re-run: removes existing job-hunter crons first.
$ErrorActionPreference = "Stop"

# Authenticate to the gateway with the configured token (avoids device-scope prompts)
$config = Get-Content "$env:USERPROFILE\.openclaw\openclaw.json" -Raw | ConvertFrom-Json
$env:OPENCLAW_GATEWAY_TOKEN = $config.gateway.auth.token

$existing = openclaw cron list --json | ConvertFrom-Json
$jobs = if ($existing -is [array]) { $existing } else { $existing.jobs }
foreach ($j in $jobs) {
    if ($j.name -like "job-hunter-*") {
        Write-Host "Removing existing cron: $($j.name)"
        openclaw cron rm $j.id | Out-Null
    }
}

$scanPrompt = "Run the job-scout skill from the job-hunter workspace (C:\Users\pwilk\job-hunter): scan for new AI/ML/Data job postings, record them in the tracker DB, then run job-match to score them. For any job that reaches pending_approval, send Phillip the approval card. Do NOT apply to anything - applications require explicit approval."

$reportPrompt = "Run the application-tracker skill's daily report from the job-hunter workspace (C:\Users\pwilk\job-hunter): query v_pipeline in data\jobs.db and send Phillip the daily summary (pending approvals first, then today's found/prepared/applied counts, interviews, follow-ups due, totals). Do NOT apply to anything."

$tz = "America/New_York"

openclaw cron add --name "job-hunter-scan-morning" --cron "0 7 * * *"  --tz $tz --session isolated --message $scanPrompt
openclaw cron add --name "job-hunter-scan-midday"  --cron "0 12 * * *" --tz $tz --session isolated --message $scanPrompt
openclaw cron add --name "job-hunter-scan-evening" --cron "0 18 * * *" --tz $tz --session isolated --message $scanPrompt
openclaw cron add --name "job-hunter-daily-report" --cron "0 20 * * *" --tz $tz --session isolated --message $reportPrompt

Write-Host ""
openclaw cron list
