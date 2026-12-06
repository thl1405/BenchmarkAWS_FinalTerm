# Tạo 3 S3 buckets nền tảng, bật Block Public Access, mã hóa AES256 và gắn Tags
. "$PSScriptRoot\00_config.ps1"
$ErrorActionPreference = "Stop"

function Invoke-WithTempJson {
    param([string]$Content, [scriptblock]$Action)
    $tmp = [System.IO.Path]::GetTempFileName()
    try {
        [System.IO.File]::WriteAllText($tmp, $Content, [System.Text.Encoding]::ASCII)
        & $Action ("file://" + $tmp)
    } finally {
        if (Test-Path -LiteralPath $tmp) {
            [System.IO.File]::Delete($tmp)
        }
    }
}

$buckets = @($RawBucket, $ProcessedBucket, $ResultsBucket)
$existingRaw = aws s3api list-buckets --query "Buckets[].Name" --output text
$existingBuckets = if ($existingRaw) { $existingRaw -split "\s+" } else { @() }

foreach ($bucket in $buckets) {
    if ($existingBuckets -contains $bucket) {
        Write-Host ">>> S3 bucket already exists: $bucket" -ForegroundColor Gray
    } else {
        Write-Host ">>> Creating S3 bucket: $bucket ($Region)" -ForegroundColor Cyan
        aws s3api create-bucket --bucket $bucket --region $Region | Out-Null
        if ($LASTEXITCODE -ne 0) { throw "Failed to create bucket $bucket" }
    }

    Write-Host ">>> Enabling Block Public Access on $bucket" -ForegroundColor Yellow
    $bpaJson = @{
        BlockPublicAcls       = $true
        IgnorePublicAcls      = $true
        BlockPublicPolicy     = $true
        RestrictPublicBuckets = $true
    } | ConvertTo-Json -Compress
    Invoke-WithTempJson -Content $bpaJson -Action { param($f) aws s3api put-public-access-block --bucket $bucket --public-access-block-configuration $f }
    if ($LASTEXITCODE -ne 0) { throw "Failed to set public access block on $bucket" }

    Write-Host ">>> Enabling AES256 Default Encryption on $bucket" -ForegroundColor Yellow
    $encJson = @{
        Rules = @(
            @{
                ApplyServerSideEncryptionByDefault = @{
                    SSEAlgorithm = "AES256"
                }
            }
        )
    } | ConvertTo-Json -Depth 5 -Compress
    Invoke-WithTempJson -Content $encJson -Action { param($f) aws s3api put-bucket-encryption --bucket $bucket --server-side-encryption-configuration $f }
    if ($LASTEXITCODE -ne 0) { throw "Failed to set encryption on $bucket" }

    Write-Host ">>> Applying Tags (Project=$ProjectTag, Owner=$StudentId) on $bucket" -ForegroundColor Green
    $tagJson = @{
        TagSet = @(
            @{ Key = "Project"; Value = $ProjectTag },
            @{ Key = "Owner"; Value = $StudentId },
            @{ Key = "Environment"; Value = "LearnerLab" },
            @{ Key = "Week"; Value = "Week1" }
        )
    } | ConvertTo-Json -Depth 4 -Compress
    Invoke-WithTempJson -Content $tagJson -Action { param($f) aws s3api put-bucket-tagging --bucket $bucket --tagging $f }
    if ($LASTEXITCODE -ne 0) { throw "Failed to tag bucket $bucket" }
}

Write-Host ">>> Creating prefix folders in $RawBucket and $ProcessedBucket" -ForegroundColor Cyan
aws s3api put-object --bucket $RawBucket --key "sample_baseline/csv/" | Out-Null
$formats = @("csv", "json", "parquet", "orc", "avro")
foreach ($fmt in $formats) {
    aws s3api put-object --bucket $ProcessedBucket --key "$fmt/" | Out-Null
}

Write-Host "Done S3 foundation setup." -ForegroundColor Green
