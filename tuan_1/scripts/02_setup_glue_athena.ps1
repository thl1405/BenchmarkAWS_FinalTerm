# Tạo AWS Glue Data Catalog Database và Amazon Athena Workgroup (có scan-size limit + Tags)
. "$PSScriptRoot\00_config.ps1"

Write-Host ">>> Creating Glue Database: $GlueDatabase" -ForegroundColor Cyan
$dbInput = "{`"Name`":`"$GlueDatabase`",`"Description`":`"Benchmarking CSV, JSON, Parquet, ORC, Avro and Compression`"}"
aws glue create-database --region $Region --database-input $dbInput

Write-Host ">>> Creating Athena Workgroup: $AthenaWorkgroup (Scan Limit: $ScanLimitBytes bytes)" -ForegroundColor Cyan
$wgConfig = "{`"ResultConfiguration`":{`"OutputLocation`":`"s3://$ResultsBucket/queries/`"},`"EnforceWorkGroupConfiguration`":true,`"PublishCloudWatchMetricsEnabled`":true,`"BytesScannedCutoffPerQuery`":$ScanLimitBytes}"
$wgTags = "[{`"Key`":`"Project`",`"Value`":`"$ProjectTag`"},{`"Key`":`"Owner`",`"Value`":`"$StudentId`"}]"

aws athena create-work-group `
    --region $Region `
    --name $AthenaWorkgroup `
    --description "Workgroup for Data Formats Benchmark with 1GB scan-size limit" `
    --configuration $wgConfig `
    --tags $wgTags

Write-Host "Done Glue & Athena foundation setup." -ForegroundColor Green
