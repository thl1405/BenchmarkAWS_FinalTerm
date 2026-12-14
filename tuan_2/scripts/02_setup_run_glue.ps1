# Tạo và chạy AWS Glue Crawler (raw_v2) + AWS Glue ETL Job (5 formats x 3 compressions + partitioned)
. "$PSScriptRoot\..\..\tuan_1\scripts\00_config.ps1"
$ErrorActionPreference = "Stop"

$WeekTag = "Week2"
$CrawlerName = "benchmark-raw-v2-crawler"
$GlueJobName = "benchmark-convert-formats-job"
$GlueScriptLocal = Join-Path $PSScriptRoot "..\glue\convert_formats_job.py"
$GlueScriptS3 = "s3://$RawBucket/glue_scripts/convert_formats_job.py"
$RawV2S3Path = "s3://$RawBucket/dataset_v2/csv/"

$accountId = aws sts get-caller-identity --query "Account" --output text
$labRoleArn = "arn:aws:iam::${accountId}:role/LabRole"

Write-Host ">>> Uploading Glue ETL PySpark script to $GlueScriptS3" -ForegroundColor Cyan
aws s3 cp $GlueScriptLocal $GlueScriptS3 --region $Region
if ($LASTEXITCODE -ne 0) { throw "Failed to upload Glue script." }

# 1. Create or update Glue Crawler
$existingCrawlersRaw = aws glue list-crawlers --region $Region --query "CrawlerNames" --output text
$existingCrawlers = if ($existingCrawlersRaw) { $existingCrawlersRaw -split "\s+" } else { @() }

$targetsFile = [System.IO.Path]::GetTempFileName()
try {
    $targetsJson = @{
        S3Targets = @(
            @{ Path = $RawV2S3Path }
        )
    } | ConvertTo-Json -Depth 4 -Compress
    [System.IO.File]::WriteAllText($targetsFile, $targetsJson, [System.Text.Encoding]::ASCII)

    if ($existingCrawlers -contains $CrawlerName) {
        Write-Host ">>> Glue Crawler already exists: $CrawlerName" -ForegroundColor Gray
    } else {
        Write-Host ">>> Creating Glue Crawler: $CrawlerName" -ForegroundColor Cyan
        aws glue create-crawler `
            --region $Region `
            --name $CrawlerName `
            --role $labRoleArn `
            --database-name $GlueDatabase `
            --table-prefix "crawled_" `
            --targets "file://$targetsFile" `
            --tags "Project=$ProjectTag,Owner=$StudentId,Environment=LearnerLab,Week=$WeekTag"
        if ($LASTEXITCODE -ne 0) { throw "Failed to create Glue Crawler." }
    }
} finally {
    if (Test-Path -LiteralPath $targetsFile) { [System.IO.File]::Delete($targetsFile) }
}

Write-Host ">>> Starting Glue Crawler: $CrawlerName" -ForegroundColor Yellow
aws glue start-crawler --region $Region --name $CrawlerName
if ($LASTEXITCODE -ne 0) { throw "Failed to start Glue Crawler." }

Write-Host ">>> Waiting for Glue Crawler to complete..." -ForegroundColor Yellow
for ($i = 0; $i -lt 40; $i++) {
    Start-Sleep -Seconds 10
    $state = aws glue get-crawler --region $Region --name $CrawlerName --query "Crawler.State" --output text
    Write-Host "    Crawler state: $state"
    if ($state -eq "READY") { break }
}

# 2. Create or update Glue ETL Job (Glue 4.0, G.1X, 2 workers, MaxConcurrentRuns = 1, LabRole)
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
        "--RAW_S3_PATH"                      = $RawV2S3Path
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
            --tags "Project=$ProjectTag,Owner=$StudentId,Environment=LearnerLab,Week=$WeekTag"
        if ($LASTEXITCODE -ne 0) { throw "Failed to create Glue Job." }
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

for ($i = 0; $i -lt 90; $i++) {
    Start-Sleep -Seconds 15
    $runInfo = aws glue get-job-run --region $Region --job-name $GlueJobName --run-id $runId --output json | ConvertFrom-Json
    $jobState = $runInfo.JobRun.JobRunState
    $execSec = $runInfo.JobRun.ExecutionTime
    Write-Host "    Job state: $jobState (${execSec}s)"
    if ($jobState -in @("SUCCEEDED", "FAILED", "STOPPED", "TIMEOUT", "ERROR")) {
        if ($jobState -ne "SUCCEEDED") {
            throw "Glue Job $GlueJobName ended with state $jobState : $($runInfo.JobRun.ErrorMessage)"
        }
        break
    }
}

Write-Host "Done Glue Crawler & ETL Job!" -ForegroundColor Green
