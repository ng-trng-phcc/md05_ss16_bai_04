# So sánh và lọc metadata

| Chỉ số | Baseline console | Enriched console | Enriched file |
|---|---:|---:|---:|
| JSON hợp lệ / dòng vật lý | 26 / 26 | 26 / 26 | 26 / 26 |
| JSON lỗi / key trùng | 0 / 0 | 0 / 0 | 0 / 0 |
| app_name / env đúng | 0 / 0 | 26 / 26 | 26 / 26 |
| Coverage | 0% | 100% | 100% |
| Exception có stack_trace | 1 | 1 | 1 |

Baseline file cũng có 26 event hợp lệ và coverage 0%; từng cặp console/file được so sánh thực tế là giống nhau. Không yêu cầu tổng event giữa hai lần chạy luôn bằng nhau. [Baseline gốc](evidence/baseline-json.log), [enriched gốc](evidence/enriched-json.log), [chi tiết máy đọc](evidence/metadata-validation.json).

Đã thực hiện trên log thật:
```bash
jq -sc '[.[] | select(.app_name == "order-service")] | length' docs/evidence/enriched-json.log
jq -sc '[.[] | select(.env == "production")] | length' docs/evidence/enriched-json.log
jq -sc '[.[] | select(.app_name == "order-service" and .env == "production" and .level == "ERROR") | {timestamp: .["@timestamp"], app_name, env, level, message}]' docs/evidence/enriched-json.log
```

Kết quả lần lượt 26, 26, 3; ba bản ghi ERROR gồm hai probe lỗi cố ý bài 01 và một controlled exception có stack_trace/nested cause. [Kết quả lọc thực](evidence/metadata-filter-results.json). Không thêm metadata bằng jq.

Kiến trúc tương lai: Spring Boot → SLF4J → Logback/LogstashEncoder → NDJSON + customFields → Filebeat hoặc Logstash → Elasticsearch → Kibana. Các ví dụ KQL sau chỉ minh họa, **chưa thực thi**, cần trường đã index và searchable:
```text
app_name: "order-service"
env: "production"
app_name: "order-service" and env: "production"
app_name: "order-service" and env: "production" and level: "ERROR"
```

Baseline thực tế (một event gốc):
```json
{"@timestamp":"2026-12-26T19:52:52.865775083+07:00","@version":"1","message":"JSON_INFO_PROBE: normal request processed","logger_name":"com.example.loggingdemo.controller.LoggingDemoController","thread_name":"http-nio-127.0.0.1-57279-exec-2","level":"INFO","level_value":20000,"LOG_DIR":"logs/baseline-kRl7R6"}
```

Enriched thực tế (một event gốc):
```json
{"@timestamp":"2026-12-26T19:52:55.114523603+07:00","@version":"1","message":"JSON_INFO_PROBE: normal request processed","logger_name":"com.example.loggingdemo.controller.LoggingDemoController","thread_name":"http-nio-127.0.0.1-57279-exec-2","level":"INFO","level_value":20000,"LOG_DIR":"logs/enriched-Mda6L3","app_name":"order-service","env":"production"}
```
