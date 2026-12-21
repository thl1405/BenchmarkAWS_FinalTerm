# Week 4 Step 1: Verify Glue 5M job run (402s), create & run small_vs_compacted Glue job
. "$PSScriptRoot\..\..\tuan_1\scripts\00_config.ps1"
$ErrorActionPreference = "Stop"

$EviDir = Join-Path $PSScriptRoot "..\evidence"
New-Item -ItemType Directory -Path $EviDir -Force | Out-Null

$accountId = aws sts get-caller-identity --query "Account" --output text
$labRoleArn = "arn:aws:iam::${accountId}:role/LabRole"
$ts = Get-Date -Format "yyyy-MM-dd HH:mm:ss zzz"

# 1. Capture direct AWS CLI evidence for Week 3's 402s Glue ETL job run (Lecturer feedback III.2)
Write-Host ">>> Capturing direct aws glue get-job-run evidence for benchmark-convert-formats-5m-job" -ForegroundColor Cyan
$w3JobName = "benchmark-convert-formats-5m-job"
$w3Runs = (aws glue get-job-runs --region $Region --job-name $w3JobName --output json | ConvertFrom-Json).JobRuns
if (-not $w3Runs -or $w3Runs.Count -eq 0) {
    throw "No job runs found for $w3JobName"
}
$w3RunId = $w3Runs[0].Id
$w3DetailRaw = aws glue get-job-run --region $Region --job-name $w3JobName --run-id $w3RunId --output json
$w3Detail = ($w3DetailRaw | ConvertFrom-Json).JobRun

$w3DetailRaw | Set-Content -Path "$EviDir\glue_5m_job_run_402s.json" -Encoding UTF8
$summaryLine = @(
    "CapturedAt: $ts"
    "AccountId: $accountId"
    "Region: $Region"
    "JobName: $($w3Detail.JobName)"
    "JobRunId: $($w3Detail.Id)"
    "JobRunState: $($w3Detail.JobRunState)"
    "ExecutionTime: $($w3Detail.ExecutionTime) seconds"
    "GlueVersion: $($w3Detail.GlueVersion)"
    "WorkerType: $($w3Detail.WorkerType)"
    "NumberOfWorkers: $($w3Detail.NumberOfWorkers)"
    "MaxCapacity: $($w3Detail.MaxCapacity)"
    "DPUSeconds: $($w3Detail.DPUSeconds)"
    "StartedOn: $($w3Detail.StartedOn)"
    "CompletedOn: $($w3Detail.CompletedOn)"
) -join "`r`n"
$summaryLine | Set-Content -Path "$EviDir\glue_5m_job_run_402s.txt" -Encoding UTF8
Write-Host $summaryLine -ForegroundColor Green

# 2. Upload and run Week 4 small vs medium vs compacted Glue ETL job
$GlueJobName = "benchmark-small-vs-compacted-job"
$GlueScriptLocal = Join-Path $PSScriptRoot "..\glue\small_vs_compacted_job.py"
$GlueScriptS3 = "s3://$RawBucket/glue_scripts/small_vs_compacted_job.py"
$RawV3S3Path = "s3://$RawBucket/dataset_v3/csv/"

Write-Host ">>> Uploading Week 4 Glue ETL script to $GlueScriptS3" -ForegroundColor Cyan
aws s3 cp $GlueScriptLocal $GlueScriptS3 --region $Region
if ($LASTEXITCODE -ne 0) { throw "Failed to upload Week 4 Glue script." }

$existingJobsRaw = aws glue list-jobs --region $Region --query "JobNames" --output text
$existingJobs = if ($existingJobsRaw) { $existingJobsRaw -split "\s+" } else { @() }

$cmdFile = [System.IO.Path]::GetTempFileName()
$argsFile = [System.IO.Path]::GetTempFileName()
$execFile = [System.IO.Path]::GetTempFileName()
try {
    $cmdJson = @{
        Name           = "glueetl"
        ScriptLocation = $GlueScriptS3
        PythonVersion  = "3"
    } | ConvertTo-Json -Compress
    $argsJson = @{
        "--job-language"                     = "python"
        "--enable-metrics"                   = "true"
        "--enable-continuous-cloudwatch-log" = "true"
        "--RAW_S3_PATH"                      = $RawV3S3Path
        "--PROCESSED_BUCKET"                 = $ProcessedBucket
    } | ConvertTo-Json -Compress
    $execJson = @{ MaxConcurrentRuns = 1 } | ConvertTo-Json -Compress

    [System.IO.File]::WriteAllText($cmdFile, $cmdJson, [System.Text.Encoding]::ASCII)
    [System.IO.File]::WriteAllText($argsFile, $argsJson, [System.Text.Encoding]::ASCII)
    [System.IO.File]::WriteAllText($execFile, $execJson, [System.Text.Encoding]::ASCII)

    if ($existingJobs -contains $GlueJobName) {
        Write-Host ">>> Glue Job already exists: $GlueJobName" -ForegroundColor Gray
    } else {
        Write-Host ">>> Creating Glue ETL Job: $GlueJobName (G.1X, 2 workers, MaxConcurrentRuns=1)" -ForegroundColor Cyan
        aws glue create-job `
            --region $Region `
            --name $GlueJobName `
            --role $labRoleArn `
            --glue-version "4.0" `
            --worker-type "G.1X" `
            --number-of-workers 2 `
            --execution-property "file://$execFile" `
            --command "file://$cmdFile" `
            --default-arguments "file://$argsFile" `
            --tags "Project=$ProjectTag,Owner=$StudentId,Environment=LearnerLab,Week=Week4"
        if ($LASTEXITCODE -ne 0) { throw "Failed to create Glue Job $GlueJobName" }
    }
} finally {
    foreach ($f in @($cmdFile, $argsFile, $execFile)) {
        if (Test-Path -LiteralPath $f) { [System.IO.File]::Delete($f) }
    }
}

Write-Host ">>> Starting Glue ETL Job: $GlueJobName" -ForegroundColor Yellow
$runId = aws glue start-job-run --region $Region --job-name $GlueJobName --query "JobRunId" --output text
if ($LASTEXITCODE -ne 0 -or [string]::IsNullOrWhiteSpace($runId)) { throw "Failed to start Glue Job." }
Write-Host "    JobRunId: $runId" -ForegroundColor Cyan

for ($i = 0; $i -lt 80; $i++) {
    Start-Sleep -Seconds 15
    $runInfo = aws glue get-job-run --region $Region --job-name $GlueJobName --run-id $runId --output json | ConvertFrom-Json
    $jobState = $runInfo.JobRun.JobRunState
    $execSec = $runInfo.JobRun.ExecutionTime
    Write-Host "    Job state: $jobState (${execSec}s)"
    if ($jobState -in @("SUCCEEDED", "FAILED", "STOPPED", "TIMEOUT", "ERROR")) {
        if ($jobState -ne "SUCCEEDED") {
            throw "Glue Job $GlueJobName ended with state $jobState : $($runInfo.JobRun.ErrorMessage)"
        }
        ($runInfo | ConvertTo-Json -Depth 10) | Set-Content -Path "$EviDir\glue_w4_file_size_job_run.json" -Encoding UTF8
        break
    }
}

Write-Host "Done Week 4 Step 1!" -ForegroundColor Green
