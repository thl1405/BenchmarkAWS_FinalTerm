# Week 4 Step 3: CloudWatch Datapoints snapshot, Cost Explorer report, IaC test stack cleanup & verification
. "$PSScriptRoot\..\..\tuan_1\scripts\00_config.ps1"
$ErrorActionPreference = "Stop"

$EviDir = Join-Path $PSScriptRoot "..\evidence"
New-Item -ItemType Directory -Path $EviDir -Force | Out-Null
$accountId = aws sts get-caller-identity --query "Account" --output text
$ts = Get-Date -Format "yyyy-MM-dd HH:mm:ss zzz"

# 1. CLOUDWATCH DATAPOINTS (wide 3-day window so Athena/Glue Datapoints are non-empty!)
Write-Host ">>> Collecting CloudWatch metrics with Datapoints (3-day UTC window)" -ForegroundColor Cyan
$endUtc = (Get-Date).ToUniversalTime().AddMinutes(10).ToString("yyyy-MM-ddTHH:mm:ssZ")
$startUtc = (Get-Date).ToUniversalTime().AddDays(-3).ToString("yyyy-MM-ddTHH:mm:ssZ")

$athenaListed = aws cloudwatch list-metrics --region $Region --namespace "AWS/Athena" --dimensions "Name=WorkGroup,Value=$AthenaWorkgroup" --output json | ConvertFrom-Json
$glueListed = aws cloudwatch list-metrics --region $Region --namespace "Glue" --output json | ConvertFrom-Json

# Note: EngineExecutionTime in AWS/Athena often uses both WorkGroup + QueryState + QueryType dimensions OR WorkGroup alone
$athenaExecDp = aws cloudwatch get-metric-statistics `
    --region $Region --namespace "AWS/Athena" --metric-name "EngineExecutionTime" `
    --dimensions "Name=WorkGroup,Value=$AthenaWorkgroup" `
    --start-time $startUtc --end-time $endUtc --period 300 --statistics Average Maximum SampleCount --output json | ConvertFrom-Json

$athenaBytesDp = aws cloudwatch get-metric-statistics `
    --region $Region --namespace "AWS/Athena" --metric-name "ProcessedBytes" `
    --dimensions "Name=WorkGroup,Value=$AthenaWorkgroup" `
    --start-time $startUtc --end-time $endUtc --period 300 --statistics Sum Maximum SampleCount --output json | ConvertFrom-Json

# Fallback: if EngineExecutionTime with WorkGroup alone is empty, grab the exact dimensions from list-metrics!
$athenaExecAlt = $null
if ($athenaExecDp.Datapoints.Count -eq 0) {
    $m = $athenaListed.Metrics | Where-Object { $_.MetricName -eq "EngineExecutionTime" } | Select-Object -First 1
    if ($m) {
        $dimArgs = @()
        foreach ($d in $m.Dimensions) { $dimArgs += "Name=$($d.Name),Value=$($d.Value)" }
        $athenaExecAlt = aws cloudwatch get-metric-statistics `
            --region $Region --namespace "AWS/Athena" --metric-name "EngineExecutionTime" `
            --dimensions $dimArgs `
            --start-time $startUtc --end-time $endUtc --period 300 --statistics Average Maximum SampleCount --output json | ConvertFrom-Json
    }
}

$glueTaskDp = aws cloudwatch get-metric-statistics `
    --region $Region --namespace "Glue" --metric-name "glue.driver.aggregate.numCompletedTasks" `
    --dimensions "Name=JobName,Value=benchmark-convert-formats-5m-job" "Name=JobRunId,Value=ALL" "Name=Type,Value=count" `
    --start-time $startUtc --end-time $endUtc --period 300 --statistics Maximum Sum SampleCount --output json | ConvertFrom-Json

# Update CloudWatch Dashboard to use a 3-day default & exact verified metrics
$dashName = "BenchmarkDataFormats-$StudentId-Live"
$execMetricArray = if ($athenaExecDp.Datapoints.Count -gt 0) {
    @("AWS/Athena", "EngineExecutionTime", "WorkGroup", $AthenaWorkgroup)
} elseif ($athenaExecAlt -and $athenaExecAlt.Datapoints.Count -gt 0) {
    $arr = @("AWS/Athena", "EngineExecutionTime")
    $m = $athenaListed.Metrics | Where-Object { $_.MetricName -eq "EngineExecutionTime" } | Select-Object -First 1
    foreach ($d in $m.Dimensions) { $arr += $d.Name; $arr += $d.Value }
    $arr
} else {
    @("AWS/Athena", "EngineExecutionTime", "WorkGroup", $AthenaWorkgroup)
}

$dashBody = @{
    start = "-PT72H"
    widgets = @(
        @{
            type = "metric"; x = 0; y = 0; width = 12; height = 6
            properties = @{
                metrics = ,($execMetricArray)
                period = 300; stat = "Average"; region = $Region
                title = "Athena ($AthenaWorkgroup) - EngineExecutionTime (ms)"
            }
        },
        @{
            type = "metric"; x = 12; y = 0; width = 12; height = 6
            properties = @{
                metrics = ,(@("AWS/Athena", "ProcessedBytes", "WorkGroup", $AthenaWorkgroup))
                period = 300; stat = "Sum"; region = $Region
                title = "Athena ($AthenaWorkgroup) - ProcessedBytes"
            }
        },
        @{
            type = "metric"; x = 0; y = 6; width = 24; height = 6
            properties = @{
                metrics = @(
                    @("Glue", "glue.driver.aggregate.numCompletedTasks", "JobName", "benchmark-convert-formats-5m-job", "JobRunId", "ALL", "Type", "count"),
                    @("Glue", "glue.driver.aggregate.numCompletedTasks", "JobName", "benchmark-small-vs-compacted-job", "JobRunId", "ALL", "Type", "count")
                )
                period = 300; stat = "Maximum"; region = $Region
                title = "AWS Glue Jobs - Completed Tasks"
            }
        }
    )
} | ConvertTo-Json -Depth 10 -Compress

$tmpDash = [System.IO.Path]::GetTempFileName()
try {
    [System.IO.File]::WriteAllText($tmpDash, $dashBody, [System.Text.Encoding]::ASCII)
    aws cloudwatch put-dashboard --region $Region --dashboard-name $dashName --dashboard-body "file://$tmpDash" | Out-Null
} finally {
    if (Test-Path -LiteralPath $tmpDash) { [System.IO.File]::Delete($tmpDash) }
}

[ordered]@{
    captured_at_local         = $ts
    window_start_utc          = $startUtc
    window_end_utc            = $endUtc
    account_id                = $accountId
    region                    = $Region
    dashboard_name            = $dashName
    athena_engine_exec_time   = $athenaExecDp
    athena_engine_exec_alt    = $athenaExecAlt
    athena_processed_bytes    = $athenaBytesDp
    glue_5m_completed_tasks   = $glueTaskDp
    athena_listed_metric_names = ($athenaListed.Metrics | Select-Object -ExpandProperty MetricName -Unique)
} | ConvertTo-Json -Depth 10 | Set-Content -Path "$EviDir\cloudwatch_datapoints_snapshot.json" -Encoding UTF8
Write-Host "    ProcessedBytes datapoints: $($athenaBytesDp.Datapoints.Count) | EngineExec datapoints: $($athenaExecDp.Datapoints.Count) (alt: $(if ($athenaExecAlt) { $athenaExecAlt.Datapoints.Count } else { 0 })) | Glue tasks datapoints: $($glueTaskDp.Datapoints.Count)" -ForegroundColor Green

# 2. COST EXPLORER SNAPSHOT
Write-Host ">>> Querying AWS Cost Explorer (2026-12-01 to tomorrow)" -ForegroundColor Cyan
$ceEnd = (Get-Date).AddDays(1).ToString("yyyy-MM-dd")
$ceResult = $null
try {
    $ceRaw = aws ce get-cost-and-usage `
        --time-period "Start=2026-12-01,End=$ceEnd" `
        --granularity MONTHLY `
        --metrics UnblendedCost UsageQuantity `
        --group-by "Type=DIMENSION,Key=SERVICE" `
        --output json 2>&1
    if ($LASTEXITCODE -eq 0) {
        $ceResult = $ceRaw | ConvertFrom-Json
    } else {
        $ceResult = @{ error = "$ceRaw" }
    }
} catch {
    $ceResult = @{ error = $_.Exception.Message }
}

[ordered]@{
    captured_at_local = $ts
    account_id        = $accountId
    period_start      = "2026-12-01"
    period_end        = $ceEnd
    cost_explorer     = $ceResult
} | ConvertTo-Json -Depth 10 | Set-Content -Path "$EviDir\cost_explorer_snapshot.json" -Encoding UTF8
Write-Host ">>> Saved cost_explorer_snapshot.json" -ForegroundColor Green

# 3. CLEANUP TEMPORARY WEEK 3 CLOUDFORMATION TEST STACK (benchmark-formats-iac-w3)
Write-Host ">>> Cleaning up temporary CloudFormation test stack: benchmark-formats-iac-w3" -ForegroundColor Yellow
$iacStack = "benchmark-formats-iac-w3"
$activeStacks = aws cloudformation list-stacks --region $Region --stack-status-filter CREATE_COMPLETE UPDATE_COMPLETE --query "StackSummaries[].StackName" --output text
if ($activeStacks -and ($activeStacks -split "\s+") -contains $iacStack) {
    # Empty IaC test buckets first if any objects exist
    foreach ($b in @("benchmark-raw-$StudentId-iac-w3", "benchmark-processed-$StudentId-iac-w3", "benchmark-results-$StudentId-iac-w3")) {
        aws s3 rm "s3://$b" --recursive --region $Region 2>$null | Out-Null
    }
    aws cloudformation delete-stack --region $Region --stack-name $iacStack
    aws cloudformation wait stack-delete-complete --region $Region --stack-name $iacStack
    Write-Host "    Deleted stack $iacStack (DELETE_COMPLETE)" -ForegroundColor Green
} else {
    Write-Host "    Stack $iacStack not active (already deleted)" -ForegroundColor Gray
}

# 4. VERIFY ZERO IDLE COMPUTE & CURRENT RESOURCES
$ec2Running = (aws ec2 describe-instances --region $Region --filters "Name=instance-state-name,Values=running" --query "Reservations[].Instances[].InstanceId" --output json | ConvertFrom-Json)
$rdsInstances = (aws rds describe-db-instances --region $Region --query "DBInstances[].DBInstanceIdentifier" --output json 2>$null | ConvertFrom-Json)
$remainingBuckets = (aws s3api list-buckets --query "Buckets[].Name" --output json | ConvertFrom-Json)
$remainingStacks = (aws cloudformation list-stacks --region $Region --stack-status-filter CREATE_COMPLETE UPDATE_COMPLETE --query "StackSummaries[].{Name:StackName,Status:StackStatus}" --output json | ConvertFrom-Json)
$runningGlue = (aws glue get-job-runs --region $Region --job-name benchmark-small-vs-compacted-job --query "JobRuns[?JobRunState=='RUNNING'].Id" --output json | ConvertFrom-Json)

[ordered]@{
    captured_at_local         = $ts
    account_id                = $accountId
    region                    = $Region
    deleted_iac_stack         = $iacStack
    running_ec2_instances     = $ec2Running
    rds_instances             = $rdsInstances
    running_glue_jobs         = $runningGlue
    remaining_s3_buckets      = $remainingBuckets
    remaining_cfn_stacks      = $remainingStacks
    idle_compute_cost_risk    = if (($ec2Running.Count -eq 0) -and ($rdsInstances.Count -eq 0) -and ($runningGlue.Count -eq 0)) { "NONE" } else { "CHECK_RESOURCES" }
} | ConvertTo-Json -Depth 6 | Set-Content -Path "$EviDir\cleanup_verification.json" -Encoding UTF8
Write-Host ">>> Saved cleanup_verification.json" -ForegroundColor Green
