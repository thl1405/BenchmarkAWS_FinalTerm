# Cấu hình dùng chung cho hạ tầng Tuần 1 (AWS Learner Lab)
$Region = "us-east-1"
$StudentId = "24110275"
$ProjectTag = "BenchmarkDataFormats"

$RawBucket = "benchmark-raw-$StudentId"
$ProcessedBucket = "benchmark-processed-$StudentId"
$ResultsBucket = "benchmark-athena-results-$StudentId"

$GlueDatabase = "benchmark_formats_db"
$AthenaWorkgroup = "benchmark-wg"
# Giới hạn 1 GB mỗi truy vấn (1073741824 bytes) để kiểm soát chi phí
$ScanLimitBytes = 1073741824
