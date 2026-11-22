---
name: eshop-performance
description: Thiết kế, chạy và phân tích các profile kiểm thử hiệu năng API có thể lặp lại cho backend demo EShop bằng k6, workflow dùng dữ liệu CSV và báo cáo dựa trên minh chứng.
---

# Quy trình kiểm thử hiệu năng API EShop

Dùng Skill này khi được yêu cầu chuẩn bị hoặc chạy lặp lại Load, Stress, Spike hay Soak trên backend demo EShop. Coi mã nguồn repository là căn cứ cho hành vi endpoint; coi PDF bài tập là yêu cầu deliverable, không phải cho phép tạo số liệu giả.

## Quy trình

1. Đọc đề bài, README và tài liệu API của repository. Kiểm tra route backend và khởi tạo database trước khi thiết kế tải. Lưu ý `database.js` của demo xóa và tạo lại bảng khi được import; chỉ chạy trên bản sao database dùng một lần.
2. Ánh xạ cùng một workflow đầu-cuối vào endpoint xác thực, endpoint đọc và endpoint giao dịch. Đối chiếu body, header xác thực và dạng phản hồi với mã. Dùng thông tin đăng nhập hợp lệ cho tải thông thường, trừ khi mục tiêu rõ ràng là kiểm tra khóa tài khoản.
3. Đưa dữ liệu ổn định vào CSV và tránh để các VU đồng thời dùng chung tài khoản có trạng thái thay đổi, trừ khi chủ đích đó được ghi rõ. Không đưa dữ liệu cá nhân thật hay thông tin đăng nhập production vào tệp kiểm thử.
4. Tạo plan Load, Stress và Spike riêng cho cùng workflow. Bắt đầu Load thận trọng. Tăng Stress theo nấc có điều kiện dừng. Spike nên ngắn và có thời gian quan sát hồi phục. Chỉ chạy Soak 10–15 phút ở mức tải đã biết là ổn định.
5. Chỉ chạy trên môi trường kiểm thử tách biệt với database bản sao dùng một lần. Lưu metric thô, lệnh chạy chính xác, phiên bản công cụ, thời gian, thông tin máy và mẫu tài nguyên backend. Không sửa output thô. Ghi lại mọi lỗi script/setup; lượt chạy lỗi không phải kết quả hiệu năng.
6. Phân tích percentile, tốc độ, lỗi và check từ quan sát thô. Kiểm chứng mọi nhận định AI với metric thô; phân biệt metric theo request và kết quả theo iteration. Nêu rõ giả định và phần thiếu khả năng quan sát.
7. Tách riêng phát hiện mã nguồn, giới hạn SUT và đề xuất tối ưu khả thi. Dùng TODO cho minh chứng chỉ sinh viên tự có thể tạo (giọng nói/video, liên kết repository cá nhân, ảnh phần cứng); không tạo ảnh, giọng, log hay danh tính máy cũ giả.

## Điểm cần rà soát riêng cho EShop

Kiểm tra mã hiện tại trước khi dựa vào các thông tin này vì triển khai có thể thay đổi. Phiên bản được cung cấp dùng một tài khoản demo; tăng bộ đếm đăng nhập sai thêm hai và khóa ba phút; lưu giỏ trong bộ nhớ server; tin tổng tiền checkout từ client; nối chuỗi tìm kiếm sản phẩm vào SQL; và chỉ kiểm tra JWT ở một số route admin. Hãy tách lỗi chức năng khỏi nhận định hiệu năng. Các hành vi này ảnh hưởng việc cô lập tải, tính đúng đắn và diễn giải.

## Yêu cầu báo cáo

Với mỗi profile, ghi VU/thời gian, endpoint, đường dẫn artifact thô, số request, thông lượng, percentile độ trễ, tỷ lệ lỗi/check và bằng chứng CPU/bộ nhớ backend. Ghi cấu hình máy và xác minh danh tính máy với triển khai của sinh viên. Giữ nguyên prompt và output AI chính xác, sau đó ghi lại hiệu chỉnh của người học. Bài critique cần phản ánh quá trình xem xét của sinh viên.

Với CI, dùng dữ liệu seed tách biệt, baseline theo runner, p95 theo endpoint và ngưỡng lỗi, chạy lại một lần khi regression ở vùng giáp ranh, giữ artifact và thảo luận đánh đổi chi phí/nhiễu.
