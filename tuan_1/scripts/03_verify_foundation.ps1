# Kiểm tra toàn bộ tài nguyên nền tảng Tuần 1 và xuất snapshot minh chứng CLI
. "$PSScriptRoot\00_config.ps1"
$ErrorActionPreference = "Stop"

$timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss zzz"
$identity = aws sts get-caller-identity --output json | ConvertFrom-Json

Write-Host "=== TIMESTAMP ===" -ForegroundColor Cyan
Write-Host $timestamp

Write-Host "`n=== AWS IDENTITY & REGION ===" -ForegroundColor Cyan
$identity | Format-List
Write-Host "Configured Region: $Region"

$labRole = aws iam get-role --role-name LabRole --query "Role.{RoleName:RoleName,Arn:Arn}" --output json | ConvertFrom-Json

$bucketSnapshots = @()
Write-Host "`n=== S3 BUCKETS, ENCRYPTION, BPA & TAGS ===" -ForegroundColor Cyan
foreach ($bucket in @($RawBucket, $ProcessedBucket, $ResultsBucket)) {
    Write-Host "Bucket: $bucket" -ForegroundColor Yellow
    $tags = (aws s3api get-bucket-tagging --bucket $bucket --output json | ConvertFrom-Json).TagSet
    $bpa = (aws s3api get-public-access-block --bucket $bucket --output json | ConvertFrom-Json).PublicAccessBlockConfiguration
    $enc = (aws s3api get-bucket-encryption --bucket $bucket --output json | ConvertFrom-Json).ServerSideEncryptionConfiguration.Rules
    $tags | Format-Table Key, Value -AutoSize
    $bucketSnapshots += [ordered]@{
        bucket               = $bucket
        public_access_block  = $bpa
        encryption           = $enc
        tags                 = $tags
    }
}

Write-Host "`n=== GLUE DATABASE ===" -ForegroundColor Cyan
$glueDb = (aws glue get-database --name $GlueDatabase --region $Region --output json | ConvertFrom-Json).Database
$dbArn = "arn:aws:glue:${Region}:$($identity.Account):database/$GlueDatabase"
$glueTags = (aws glue get-tags --resource-arn $dbArn --region $Region --output json | ConvertFrom-Json).Tags
[PSCustomObject]@{ Name = $glueDb.Name; Description = $glueDb.Description; CreateTime = $glueDb.CreateTime } | Format-Table -AutoSize

Write-Host "`n=== ATHENA WORKGROUP ===" -ForegroundColor Cyan
$athenaWg = (aws athena get-work-group --work-group $AthenaWorkgroup --region $Region --output json | ConvertFrom-Json).WorkGroup
$wgArn = "arn:aws:athena:${Region}:$($identity.Account):workgroup/$AthenaWorkgroup"
$wgTags = (aws athena list-tags-for-resource --resource-arn $wgArn --region $Region --output json | ConvertFrom-Json).Tags
[PSCustomObject]@{
    Name            = $athenaWg.Name
    State           = $athenaWg.State
    ScanLimitBytes  = $athenaWg.Configuration.BytesScannedCutoffPerQuery
    EnforceConfig   = $athenaWg.Configuration.EnforceWorkGroupConfiguration
    OutputLocation  = $athenaWg.Configuration.ResultConfiguration.OutputLocation
} | Format-Table -AutoSize

$evidenceDir = Join-Path $PSScriptRoot "..\evidence"
if (-not (Test-Path $evidenceDir)) { New-Item -ItemType Directory -Path $evidenceDir | Out-Null }
$snapshotPath = Join-Path $evidenceDir "aws_foundation_snapshot.json"

[ordered]@{
    captured_at_local = $timestamp
    region            = $Region
    student_name      = "Tran Huu Loc"
    student_id        = $StudentId
    caller_identity   = $identity
    iam_role          = $labRole
    s3_buckets        = $bucketSnapshots
    glue_database     = @{
        database = $glueDb
        tags     = $glueTags
    }
    athena_workgroup  = @{
        workgroup = $athenaWg
        tags      = $wgTags
    }
} | ConvertTo-Json -Depth 10 | Set-Content -Path $snapshotPath -Encoding UTF8

Write-Host "`nSaved CLI verification snapshot to: $snapshotPath" -ForegroundColor Green
