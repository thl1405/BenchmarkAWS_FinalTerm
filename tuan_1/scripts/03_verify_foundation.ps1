# Kiểm tra và in thông tin xác thực + tài nguyên nền tảng (dùng để chụp ảnh minh chứng CLI)
. "$PSScriptRoot\00_config.ps1"

Write-Host "=== TIMESTAMP ===" -ForegroundColor Cyan
Get-Date -Format "yyyy-MM-dd HH:mm:ss zzz"

Write-Host "`n=== AWS IDENTITY & REGION ===" -ForegroundColor Cyan
aws sts get-caller-identity --output table
Write-Host "Configured Region: $Region"

Write-Host "`n=== S3 BUCKETS & TAGS ===" -ForegroundColor Cyan
foreach ($bucket in @($RawBucket, $ProcessedBucket, $ResultsBucket)) {
    Write-Host "Bucket: $bucket" -ForegroundColor Yellow
    aws s3api get-bucket-tagging --bucket $bucket --output table
}

Write-Host "`n=== GLUE DATABASE ===" -ForegroundColor Cyan
aws glue get-database --name $GlueDatabase --region $Region --query "Database.{Name:Name,Description:Description,CreateTime:CreateTime}" --output table

Write-Host "`n=== ATHENA WORKGROUP ===" -ForegroundColor Cyan
aws athena get-work-group --work-group $AthenaWorkgroup --region $Region --query "WorkGroup.{Name:Name,State:State,ScanLimitBytes:Configuration.BytesScannedCutoffPerQuery,Output:Configuration.ResultConfiguration.OutputLocation}" --output table
