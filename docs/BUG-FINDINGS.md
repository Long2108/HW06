# Nhật ký phát hiện HW05

**Phạm vi chạy:** bản sao tách biệt tại `performance/runtime`; Load, Stress, Spike dùng thông tin đăng nhập seed hợp lệ và mọi request ghi nhận đều trả HTTP 200. Không thấy lỗi HTTP hay check chức năng thất bại. Soak 10 phút cũng hoàn tất với 18.000 phản hồi HTTP 200 và không check nào trượt.

Các mục dưới đây là rủi ro/lỗi phát hiện khi đọc `backend/server.js`, không phải lỗi quan sát thấy trong các profile hiệu năng:

| ID | Phát hiện | Bằng chứng trong mã | Liên quan đến phép đo | Trạng thái |
|---|---|---|---|---|
| SRC-01 | Đăng nhập sai tăng `login_attempts` thêm 2 và khóa 180 giây; yêu cầu được cung cấp ghi +1 và 30 giây. | `/api/login`, `newAttempts` và `Date.now()+180000`. | Chỉ dùng thông tin hợp lệ nên chưa kích hoạt hành vi này. | Đã ghi nhận cục bộ; chưa tạo issue GitHub. |
| SRC-02 | Checkout lưu `total_amount` do client gửi mà không tính lại từ giỏ; sau checkout không xóa giỏ trong bộ nhớ. | `/api/checkout`; `userCarts` lưu trong bộ nhớ tiến trình. | Workflow đo route giao dịch hiện tại, không xác minh tổng tiền đúng. Dữ liệu giỏ tăng trong mỗi lượt chạy. | Đã ghi nhận cục bộ; chưa tạo issue GitHub. |

Chưa đăng issue công khai vì chưa có kho mã/đích đăng được chỉ định. Có thể tạo issue kèm minh chứng cục bộ sau khi xác định đúng repository của sinh viên.
