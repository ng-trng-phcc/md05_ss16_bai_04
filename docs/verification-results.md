# Kết quả kiểm chứng

| Kiểm tra | Kỳ vọng | Thực tế | Kết quả |
|---|---|---|---|
| Encoder | Compatible | 8.1; build/test/runtime thành công | PASS |
| Baseline | JSON, không metadata | 26 hợp lệ, 0% coverage | PASS |
| customFields | Hai appender | XML và runtime console/file | PASS |
| app_name / env | order-service / production | 26 / 26 event chính xác | PASS |
| Thực thi và HTTP | 200 / 500 / 200 | 200 / 500 / 200, cả hai lần chạy | PASS |
| JSON / duplicate | Tất cả hợp lệ / 0 | 26/26; 0 duplicate, 0 trống | PASS |
| Thiếu hoặc sai metadata | 0 | 0 | PASS |
| Coverage | 100% | 100% console và file | PASS |
| Trường chuẩn | Preserved | timestamp, message, logger, thread, level | PASS |
| Exception | stack_trace + metadata | 1 event ERROR, nested cause, metadata đầy đủ | PASS |
| Lọc jq | Thành công | app 26, env 26, cả hai + ERROR 3 | PASS |

Xem [bằng chứng định lượng](evidence/metadata-validation.txt), [HTTP](evidence/http-verification.txt), [tổng kết](evidence/verification-summary.txt) và [lọc](metadata-filtering-report.md).

## SHA-256 ảnh bằng chứng

- `e75db1d43ba488b4c39f1fa4411e26e5661b971f2b56f1e539af025d1299bf9c` — `01_original_encoder_without_custom_fields.png`
- `b58988e12239bffa1e623ea078d63fbed697cb63ea96e896ad21b09534034b50` — `02_baseline_json_without_metadata.png`
- `0531c41f654a166b492c964aca8e0aaa3974672b3fa83a553fa6a9d9adaea2c9` — `03_custom_fields_configuration.png`
- `3e94b5949ef157bcb1f09ec4ddfb2700f95161a5d47360cb6c4b1fd342e29b01` — `04_application_execution_success.png`
- `152f8a91b1ba81b8065004542fc243ee173d2823397f1dc1ff8ff2cb731f4fc5` — `05_json_logs_with_custom_metadata.png`
- `75a84200c2ea52a07fdc44b6ce5d74289b7e9084c363e76698cae1b5f1e531a6` — `06_metadata_across_log_levels.png`
- `decf87c0b20ee92921afe68684c2572a22b9a9c645c7b2d0f39dda36e2ffb92f` — `07_exception_with_custom_metadata.png`
- `9ff66914ba146c1c8c530ab5cc6be4692943c8af37c58ae2d464593393c2bb73` — `08_application_environment_filtering.png`
- `cd8680aedea640ba70d9a0769d25c2f79df74e44d8b0c6e9a62191381a932a32` — `09_metadata_coverage_comparison.png`
- `f345c2ef7c7152c171b9b09315e74894b5997a089a32f3b09e889fc0004de871` — `10_all_json_events_metadata_verified.png`
- `3677ca37edfb6234fdc034fdb255b3020407f5bf4fb49c9fcdf5480c18695b04` — `11_custom_metadata_verification_passed.png`
