# Báo cáo metadata JSON

Fixture giáo dục kế thừa commit `fd858e87b3ff09bdaaff9ad5af9a872b120c21c5` của SS16 bài 03, có controller, profile bài 01 và rolling policy bài 02. `order-service` và `production` là nhãn giả lập theo đề, không khẳng định đây là dịch vụ quản lý đơn hàng production.

Cấu hình ban đầu:
```xml
<encoder class="net.logstash.logback.encoder.LogstashEncoder">
    <!-- Missing custom fields -->
</encoder>
```

Encoder JSON thiếu thông tin ứng dụng và môi trường khiến việc lọc nhiều nguồn cần bổ sung metadata ở nơi khác. Cấu hình cuối đầy đủ:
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

`customFields` là object JSON được LogstashEncoder thêm vào root của từng event ở cả console và file: chuỗi `app_name=order-service`, `env=production`. Các trường chuẩn như `@timestamp`, `message`, `logger_name`, `thread_name`, `level` và `stack_trace` vẫn tồn tại. RollingFileAppender tiếp tục dùng 10MB và 30 kỳ ngày; không chạy lại workload lớn.

Đây là metadata global tĩnh; khi chạy dev, `env` vẫn là `production`, không được suy ra từ Spring Profile. Mức log dev DEBUG và prod INFO vẫn do cấu hình profile riêng. MDC, structured arguments hoặc marker phù hợp cho request ID / trace ID thay đổi theo request, nhưng nguồn động có thể tạo key trùng; không sử dụng chúng để đáp ứng bài này. Không đưa token, mật khẩu, dữ liệu khách hàng vào metadata.

Sau ingestion, ứng dụng và môi trường có thể dùng để lọc khi trường được index. Xem [lọc thực tế](metadata-filtering-report.md) và [kết quả](verification-results.md). Trường exception và nested cause thực tế được giữ trong [event gốc](evidence/enriched-exception-event.json).
