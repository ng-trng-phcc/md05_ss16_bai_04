# Session 16 — Bài 04: Custom metadata cho JSON log

Fixture giáo dục kế thừa SS16 bài 03 commit `fd858e87b3ff09bdaaff9ad5af9a872b120c21c5`, giữ profile bài 01 và rolling file bài 02. `order-service`/`production` là nhãn tổng hợp của đề, không phải dịch vụ xử lý đơn hàng production. Java 21, Spring Boot 3.5.16, Logback 1.5.34, LogstashEncoder 8.1, Jackson 2.21.x.

Encoder ban đầu thiếu metadata, khiến việc lọc theo ứng dụng/môi trường cần bổ sung từ nguồn khác:
```xml
<encoder class="net.logstash.logback.encoder.LogstashEncoder">
    <!-- Missing custom fields -->
</encoder>
```

Cấu hình cuối đầy đủ:
```xml
<?xml version="1.0" encoding="UTF-8"?>
<configuration>
    <springProperty scope="context" name="LOG_DIR" source="demo.rotation.log-dir" defaultValue="logs"/>
    <appender name="CONSOLE" class="ch.qos.logback.core.ConsoleAppender">
        <encoder class="net.logstash.logback.encoder.LogstashEncoder">
            <customFields>{"app_name":"order-service","env":"production"}</customFields>
        </encoder>
    </appender>
    <appender name="FILE" class="ch.qos.logback.core.rolling.RollingFileAppender">
        <file>${LOG_DIR}/app.log</file>
        <append>true</append>
        <rollingPolicy class="ch.qos.logback.core.rolling.SizeAndTimeBasedRollingPolicy">
            <fileNamePattern>${LOG_DIR}/app-%d{yyyy-MM-dd}.%i.log</fileNamePattern>
            <maxFileSize>10MB</maxFileSize>
            <maxHistory>30</maxHistory>
        </rollingPolicy>
        <encoder class="net.logstash.logback.encoder.LogstashEncoder">
            <customFields>{"app_name":"order-service","env":"production"}</customFields>
        </encoder>
    </appender>
    <root level="INFO">
        <appender-ref ref="CONSOLE"/>
        <appender-ref ref="FILE"/>
    </root>
</configuration>
```

`<customFields>` cấu hình LogstashEncoder thêm metadata tĩnh vào mỗi event: hai trường chuỗi root `"app_name":"order-service"` và `"env":"production"`. Cấu hình trên cả console lẫn file, giữ `@timestamp`, message, logger, thread, level và exception stack_trace. Đây là giá trị tĩnh: chạy profile dev vẫn ghi `env=production`; profile chỉ điều chỉnh severity (dev DEBUG, prod INFO). Ngữ cảnh động như request ID có thể dùng MDC hoặc structured arguments, với kiểm soát va chạm key.

Lần chạy thực tế: baseline 26 event hợp lệ, coverage 0%; enriched 26 event hợp lệ, 0 dòng lỗi, 0 key trùng, 0 thiếu/sai hai trường, coverage 100% trên từng appender. Có 21 INFO, 2 WARN, 3 ERROR; một controlled exception giữ stack_trace và nested cause. HTTP thực tế là 200 / 500 cố ý / 200.

Lọc `jq` theo app trả 26 event, theo env trả 26, kết hợp app + env + ERROR trả 3. Dữ liệu chuẩn bị cho lọc sau ingestion, không có Elasticsearch/Kibana nào được triển khai hay kiểm thử. Ví dụ KQL minh họa khi các trường được index: `app_name: "order-service" and env: "production" and level: "ERROR"`.

```bash
mvn clean package
scripts/verify-metadata-logging.sh
```

Script dùng port loopback riêng, chạy baseline và enriched, dừng đúng PID và kiểm từng dòng bằng Python với duplicate-key hook. Xem [nghiên cứu](docs/research-notes.md), [báo cáo](docs/custom-metadata-report.md), [lọc và ví dụ KQL](docs/metadata-filtering-report.md), [kết quả](docs/verification-results.md) và [exception thực tế](docs/evidence/enriched-exception-event.json).

Baseline thực tế (một event gốc):
```json
{"@timestamp":"2026-12-26T19:52:52.865775083+07:00","@version":"1","message":"JSON_INFO_PROBE: normal request processed","logger_name":"com.example.loggingdemo.controller.LoggingDemoController","thread_name":"http-nio-127.0.0.1-57279-exec-2","level":"INFO","level_value":20000,"LOG_DIR":"logs/baseline-kRl7R6"}
```

Enriched thực tế (một event gốc):
```json
{"@timestamp":"2026-12-26T19:52:55.114523603+07:00","@version":"1","message":"JSON_INFO_PROBE: normal request processed","logger_name":"com.example.loggingdemo.controller.LoggingDemoController","thread_name":"http-nio-127.0.0.1-57279-exec-2","level":"INFO","level_value":20000,"LOG_DIR":"logs/enriched-Mda6L3","app_name":"order-service","env":"production"}
```

Event exception thực tế: các trường được chọn và stack_trace rút ngắn để hiển thị; [event gốc đầy đủ](docs/evidence/enriched-exception-event.json).
```json
{"app_name": "order-service", "env": "production", "level": "ERROR", "message": "JSON_EXCEPTION_PROBE: controlled exception occurred", "stack_trace": "java.lang.IllegalStateException: JSON_EXCEPTION_PROBE: intentional demonstration error\n\tat com.example.loggingdemo.controller.LoggingDemoController.exception(LoggingDemoController.java:26)\n\tat java.base/jdk.internal.reflect.DirectMethodHand…"}
```

## Ảnh bằng chứng

![01_original_encoder_without_custom_fields](homework/session_16/exercise_04/01_original_encoder_without_custom_fields.png)

![02_baseline_json_without_metadata](homework/session_16/exercise_04/02_baseline_json_without_metadata.png)

![03_custom_fields_configuration](homework/session_16/exercise_04/03_custom_fields_configuration.png)

![04_application_execution_success](homework/session_16/exercise_04/04_application_execution_success.png)

![05_json_logs_with_custom_metadata](homework/session_16/exercise_04/05_json_logs_with_custom_metadata.png)

![06_metadata_across_log_levels](homework/session_16/exercise_04/06_metadata_across_log_levels.png)

![07_exception_with_custom_metadata](homework/session_16/exercise_04/07_exception_with_custom_metadata.png)

![08_application_environment_filtering](homework/session_16/exercise_04/08_application_environment_filtering.png)

![09_metadata_coverage_comparison](homework/session_16/exercise_04/09_metadata_coverage_comparison.png)

![10_all_json_events_metadata_verified](homework/session_16/exercise_04/10_all_json_events_metadata_verified.png)

![11_custom_metadata_verification_passed](homework/session_16/exercise_04/11_custom_metadata_verification_passed.png)

