# Tạo AWS Glue Data Catalog Database và Amazon Athena Workgroup (có scan-size limit + Tags)
. "$PSScriptRoot\00_config.ps1"
$ErrorActionPreference = "Stop"

$accountId = aws sts get-caller-identity --query "Account" --output text
if ($LASTEXITCODE -ne 0 -or [string]::IsNullOrWhiteSpace($accountId)) {
    throw "Cannot resolve AWS Account ID via sts get-caller-identity."
}

$existingDbsRaw = aws glue get-databases --region $Region --query "DatabaseList[].Name" --output text
$existingDbs = if ($existingDbsRaw) { $existingDbsRaw -split "\s+" } else { @() }
if ($existingDbs -contains $GlueDatabase) {
    Write-Host ">>> Glue Database already exists: $GlueDatabase" -ForegroundColor Gray
} else {
    Write-Host ">>> Creating Glue Database: $GlueDatabase" -ForegroundColor Cyan
    $tmpDb = [System.IO.Path]::GetTempFileName()
    try {
        $dbJson = @{
            Name        = $GlueDatabase
            Description = "Benchmarking CSV, JSON, Parquet, ORC, Avro and Compression (Owner: $StudentId)"
        } | ConvertTo-Json -Compress
        [System.IO.File]::WriteAllText($tmpDb, $dbJson, [System.Text.Encoding]::ASCII)
        aws glue create-database --region $Region --database-input "file://$tmpDb"
        if ($LASTEXITCODE -ne 0) { throw "Failed to create Glue database $GlueDatabase" }
    } finally {
        if (Test-Path -LiteralPath $tmpDb) { [System.IO.File]::Delete($tmpDb) }
    }
}

Write-Host ">>> Tagging Glue Database: $GlueDatabase" -ForegroundColor Green
$dbArn = "arn:aws:glue:${Region}:${accountId}:database/$GlueDatabase"
aws glue tag-resource --region $Region --resource-arn $dbArn --tags-to-add "Project=$ProjectTag,Owner=$StudentId,Environment=LearnerLab,Week=Week1"
if ($LASTEXITCODE -ne 0) { throw "Failed to tag Glue database $GlueDatabase" }

$existingWgsRaw = aws athena list-work-groups --region $Region --query "WorkGroups[].Name" --output text
$existingWgs = if ($existingWgsRaw) { $existingWgsRaw -split "\s+" } else { @() }
if ($existingWgs -contains $AthenaWorkgroup) {
    Write-Host ">>> Athena Workgroup already exists: $AthenaWorkgroup" -ForegroundColor Gray
} else {
    Write-Host ">>> Creating Athena Workgroup: $AthenaWorkgroup (Scan Limit: $ScanLimitBytes bytes)" -ForegroundColor Cyan
    $tmpWg = [System.IO.Path]::GetTempFileName()
    $tmpTags = [System.IO.Path]::GetTempFileName()
    try {
        $wgJson = @{
            ResultConfiguration = @{
                OutputLocation = "s3://$ResultsBucket/queries/"
            }
            EnforceWorkGroupConfiguration   = $true
            PublishCloudWatchMetricsEnabled = $true
            BytesScannedCutoffPerQuery      = $ScanLimitBytes
        } | ConvertTo-Json -Depth 4 -Compress
        [System.IO.File]::WriteAllText($tmpWg, $wgJson, [System.Text.Encoding]::ASCII)

        $wgTagsJson = @(
            @{ Key = "Project"; Value = $ProjectTag },
            @{ Key = "Owner"; Value = $StudentId },
            @{ Key = "Environment"; Value = "LearnerLab" },
            @{ Key = "Week"; Value = "Week1" }
        ) | ConvertTo-Json -Compress
        [System.IO.File]::WriteAllText($tmpTags, $wgTagsJson, [System.Text.Encoding]::ASCII)

        aws athena create-work-group `
            --region $Region `
            --name $AthenaWorkgroup `
            --description "Workgroup for Data Formats Benchmark with 1GB scan-size limit" `
            --configuration "file://$tmpWg" `
            --tags "file://$tmpTags"
        if ($LASTEXITCODE -ne 0) { throw "Failed to create Athena Workgroup $AthenaWorkgroup" }
    } finally {
        if (Test-Path -LiteralPath $tmpWg) { [System.IO.File]::Delete($tmpWg) }
        if (Test-Path -LiteralPath $tmpTags) { [System.IO.File]::Delete($tmpTags) }
    }
}

Write-Host "Done Glue & Athena foundation setup." -ForegroundColor Green
