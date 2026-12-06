# Tạo 3 S3 buckets nền tảng, bật Block Public Access và gắn Tags
. "$PSScriptRoot\00_config.ps1"

$buckets = @($RawBucket, $ProcessedBucket, $ResultsBucket)

foreach ($bucket in $buckets) {
    Write-Host ">>> Creating S3 bucket: $bucket ($Region)" -ForegroundColor Cyan
    aws s3api create-bucket --bucket $bucket --region $Region
    if ($LASTEXITCODE -ne 0) {
        Write-Warning "Bucket $bucket may already exist or failed to create."
    }

    Write-Host ">>> Enabling Block Public Access on $bucket" -ForegroundColor Yellow
    aws s3api put-public-access-block `
        --bucket $bucket `
        --public-access-block-configuration "BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true"

    Write-Host ">>> Applying Tags (Project=$ProjectTag, Owner=$StudentId) on $bucket" -ForegroundColor Green
    $taggingJson = "{`"TagSet`":[{`"Key`":`"Project`",`"Value`":`"$ProjectTag`"},{`"Key`":`"Owner`",`"Value`":`"$StudentId`"}]}"
    aws s3api put-bucket-tagging --bucket $bucket --tagging $taggingJson
}

Write-Host ">>> Creating prefix folders in $ProcessedBucket" -ForegroundColor Cyan
$formats = @("csv", "json", "parquet", "orc", "avro")
foreach ($fmt in $formats) {
    aws s3api put-object --bucket $ProcessedBucket --key "$fmt/" | Out-Null
}

Write-Host "Done S3 foundation setup." -ForegroundColor Green
