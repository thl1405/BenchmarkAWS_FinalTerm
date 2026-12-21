# Optional: Full cleanup script to remove ALL project resources AFTER recording demo video & final grading
. "$PSScriptRoot\..\..\tuan_1\scripts\00_config.ps1"
Write-Warning "This script deletes ALL project S3 buckets, Glue crawlers/jobs/DB, Athena Workgroup, and CloudWatch Dashboard!"
$confirm = Read-Host "Type DELETE_ALL to confirm"
if ($confirm -ne "DELETE_ALL") { Write-Host "Cancelled."; exit 0 }

foreach ($b in @($RawBucket, $ProcessedBucket, $ResultsBucket)) {
    Write-Host "Emptying and deleting s3://$b"
    aws s3 rm "s3://$b" --recursive --region $Region
    aws s3api delete-bucket --bucket $b --region $Region
}

foreach ($c in @("benchmark-raw-v2-crawler", "benchmark-raw-v3-crawler")) {
    aws glue delete-crawler --name $c --region $Region 2>$null
}
foreach ($j in @("benchmark-convert-formats-job", "benchmark-convert-formats-5m-job", "benchmark-small-vs-compacted-job")) {
    aws glue delete-job --job-name $j --region $Region 2>$null
}
aws glue delete-database --name $GlueDatabase --region $Region 2>$null
aws athena delete-work-group --work-group $AthenaWorkgroup --recursive-delete-option --region $Region 2>$null
aws cloudwatch delete-dashboards --dashboard-names "BenchmarkDataFormats-$StudentId-Live" --region $Region 2>$null
Write-Host "All project resources deleted." -ForegroundColor Green
