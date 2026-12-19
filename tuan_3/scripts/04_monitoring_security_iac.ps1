# Tuần 3: CloudWatch Monitoring + Security Audit + CloudFormation IaC Deployment & Verification
. "$PSScriptRoot\..\..\tuan_1\scripts\00_config.ps1"
$ErrorActionPreference = "Stop"

$EviDir = Join-Path $PSScriptRoot "..\evidence"
$ResDir = Join-Path $PSScriptRoot "..\results"
$TemplatePath = Join-Path $PSScriptRoot "..\infrastructure\benchmark-stack.json"
New-Item -ItemType Directory -Path $EviDir, $ResDir -Force | Out-Null

$accountId = aws sts get-caller-identity --query "Account" --output text
$ts = Get-Date -Format "yyyy-MM-dd HH:mm:ss zzz"

# ==============================================================================
# 1. CLOUDWATCH DASHBOARD & METRICS/LOGS COLLECTION
# ==============================================================================
Write-Host ">>> Creating CloudWatch Dashboard for Glue & Athena (benchmark-wg)" -ForegroundColor Cyan
$dashName = "BenchmarkDataFormats-$StudentId-Live"
$dashBody = @{
    widgets = @(
        @{
            type = "metric"; x = 0; y = 0; width = 12; height = 6
            properties = @{
                metrics = @(
                    @("AWS/Athena", "EngineExecutionTime", "WorkGroup", $AthenaWorkgroup),
                    @("AWS/Athena", "TotalExecutionTime", "WorkGroup", $AthenaWorkgroup)
                )
                period = 300; stat = "Average"; region = $Region
                title = "Athena Workgroup ($AthenaWorkgroup) - Execution Time (ms)"
            }
        },
        @{
            type = "metric"; x = 12; y = 0; width = 12; height = 6
            properties = @{
                metrics = ,(
                    @("AWS/Athena", "ProcessedBytes", "WorkGroup", $AthenaWorkgroup)
                )
                period = 300; stat = "Sum"; region = $Region
                title = "Athena Workgroup ($AthenaWorkgroup) - Processed Bytes"
            }
        },
        @{
            type = "metric"; x = 0; y = 6; width = 24; height = 6
            properties = @{
                metrics = @(
                    @("Glue", "glue.driver.aggregate.numCompletedTasks", "JobName", "benchmark-convert-formats-5m-job", "JobRunId", "ALL", "Type", "count"),
                    @("Glue", "glue.driver.aggregate.elapsedTime", "JobName", "benchmark-convert-formats-5m-job", "JobRunId", "ALL", "Type", "gauge")
                )
                period = 300; stat = "Maximum"; region = $Region
                title = "AWS Glue Job - Tasks & Elapsed Time"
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

$endUtc = (Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ")
$startUtc = (Get-Date).ToUniversalTime().AddHours(-4).ToString("yyyy-MM-ddTHH:mm:ssZ")

$athenaExecMetric = aws cloudwatch get-metric-statistics `
    --region $Region `
    --namespace "AWS/Athena" `
    --metric-name "EngineExecutionTime" `
    --dimensions "Name=WorkGroup,Value=$AthenaWorkgroup" `
    --start-time $startUtc --end-time $endUtc --period 300 --statistics Average Maximum SampleCount --output json | ConvertFrom-Json

$athenaBytesMetric = aws cloudwatch get-metric-statistics `
    --region $Region `
    --namespace "AWS/Athena" `
    --metric-name "ProcessedBytes" `
    --dimensions "Name=WorkGroup,Value=$AthenaWorkgroup" `
    --start-time $startUtc --end-time $endUtc --period 300 --statistics Sum SampleCount --output json | ConvertFrom-Json

$glueLogGroups = aws logs describe-log-groups --region $Region --log-group-name-prefix "/aws-glue/jobs" --output json | ConvertFrom-Json
$recentGlueStreams = @()
if ($glueLogGroups.logGroups.Count -gt 0) {
    $lgName = $glueLogGroups.logGroups[0].logGroupName
    $streamsRaw = aws logs describe-log-streams --region $Region --log-group-name $lgName --order-by LastEventTime --descending --max-items 5 --output json 2>$null
    if ($LASTEXITCODE -eq 0 -and $streamsRaw) {
        $recentGlueStreams = ($streamsRaw | ConvertFrom-Json).logStreams
    }
}

[ordered]@{
    captured_at_local       = $ts
    account_id              = $accountId
    region                  = $Region
    dashboard_name          = $dashName
    athena_exec_time_metric = $athenaExecMetric
    athena_bytes_metric     = $athenaBytesMetric
    glue_log_groups         = $glueLogGroups.logGroups
    recent_glue_streams     = $recentGlueStreams
} | ConvertTo-Json -Depth 10 | Set-Content -Path "$EviDir\cloudwatch_monitoring_snapshot.json" -Encoding UTF8
Write-Host ">>> Saved cloudwatch_monitoring_snapshot.json" -ForegroundColor Green

# ==============================================================================
# 2. LIVE SECURITY AUDIT (S3 BPA, AES256, Tags, LabRole, Athena Enforce)
# ==============================================================================
Write-Host ">>> Running live Security Audit across S3, IAM LabRole, Glue & Athena" -ForegroundColor Cyan
$s3Audit = @()
foreach ($b in @($RawBucket, $ProcessedBucket, $ResultsBucket)) {
    $bpa = (aws s3api get-public-access-block --bucket $b --output json | ConvertFrom-Json).PublicAccessBlockConfiguration
    $enc = (aws s3api get-bucket-encryption --bucket $b --output json | ConvertFrom-Json).ServerSideEncryptionConfiguration.Rules[0].ApplyServerSideEncryptionByDefault.SSEAlgorithm
    $tags = (aws s3api get-bucket-tagging --bucket $b --output json | ConvertFrom-Json).TagSet
    $s3Audit += [ordered]@{
        bucket      = $b
        bpa_all_4   = ($bpa.BlockPublicAcls -and $bpa.IgnorePublicAcls -and $bpa.BlockPublicPolicy -and $bpa.RestrictPublicBuckets)
        encryption  = $enc
        tag_count   = $tags.Count
        tags        = $tags
    }
}

$wg = (aws athena get-work-group --work-group $AthenaWorkgroup --region $Region --output json | ConvertFrom-Json).WorkGroup
$wgTags = (aws athena list-tags-for-resource --resource-arn "arn:aws:athena:${Region}:${accountId}:workgroup/$AthenaWorkgroup" --region $Region --output json | ConvertFrom-Json).Tags
$labRole = (aws iam get-role --role-name LabRole --output json | ConvertFrom-Json).Role
$crawlerTags = (aws glue get-tags --resource-arn "arn:aws:glue:${Region}:${accountId}:crawler/benchmark-raw-v3-crawler" --region $Region --output json | ConvertFrom-Json).Tags
$jobTags = (aws glue get-tags --resource-arn "arn:aws:glue:${Region}:${accountId}:job/benchmark-convert-formats-5m-job" --region $Region --output json | ConvertFrom-Json).Tags

[ordered]@{
    captured_at_local = $ts
    account_id        = $accountId
    region            = $Region
    iam_role_arn      = $labRole.Arn
    s3_audit          = $s3Audit
    athena_workgroup  = @{
        name            = $wg.Name
        state           = $wg.State
        enforce_config  = $wg.Configuration.EnforceWorkGroupConfiguration
        scan_limit_bytes= $wg.Configuration.BytesScannedCutoffPerQuery
        cw_metrics      = $wg.Configuration.PublishCloudWatchMetricsEnabled
        tags            = $wgTags
    }
    glue_v3_tags      = @{
        crawler_tags = $crawlerTags
        job_tags     = $jobTags
    }
} | ConvertTo-Json -Depth 10 | Set-Content -Path "$EviDir\security_audit_snapshot.json" -Encoding UTF8
Write-Host ">>> Saved security_audit_snapshot.json" -ForegroundColor Green

# ==============================================================================
# 3. CLOUDFORMATION IaC VALIDATION & LIVE DEPLOYMENT
# ==============================================================================
Write-Host ">>> Validating CloudFormation template: $TemplatePath" -ForegroundColor Cyan
aws cloudformation validate-template --region $Region --template-body "file://$TemplatePath" | Out-Null

$stackName = "benchmark-formats-iac-w3"
$existingStacks = aws cloudformation list-stacks --region $Region --stack-status-filter CREATE_COMPLETE UPDATE_COMPLETE --query "StackSummaries[].StackName" --output text
if ($existingStacks -and ($existingStacks -split "\s+") -contains $stackName) {
    Write-Host ">>> CloudFormation stack already exists: $stackName" -ForegroundColor Gray
} else {
    Write-Host ">>> Deploying CloudFormation stack: $stackName" -ForegroundColor Yellow
    aws cloudformation create-stack `
        --region $Region `
        --stack-name $stackName `
        --template-body "file://$TemplatePath" `
        --tags "Key=Project,Value=$ProjectTag" "Key=Owner,Value=$StudentId" "Key=Environment,Value=LearnerLab" "Key=Week,Value=Week3-IaC" | Out-Null
    aws cloudformation wait stack-create-complete --region $Region --stack-name $stackName
}

$stackDesc = (aws cloudformation describe-stacks --region $Region --stack-name $stackName --output json | ConvertFrom-Json).Stacks[0]
$stackResources = (aws cloudformation list-stack-resources --region $Region --stack-name $stackName --output json | ConvertFrom-Json).StackResourceSummaries

[ordered]@{
    captured_at_local = $ts
    stack_name        = $stackDesc.StackName
    stack_status      = $stackDesc.StackStatus
    outputs           = $stackDesc.Outputs
    resources         = $stackResources
} | ConvertTo-Json -Depth 10 | Set-Content -Path "$EviDir\cloudformation_iac_snapshot.json" -Encoding UTF8
Write-Host ">>> CloudFormation stack $stackName status: $($stackDesc.StackStatus)" -ForegroundColor Green
