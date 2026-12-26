# Tuần 1 · Khảo sát bốn công trình

Chuyên đề hỏi liệu bộ nhớ đồ thị theo thời gian và tín hiệu đa hành vi có giúp xếp hạng sản phẩm mua ở Taobao. Tại đầu ngày, đầu vào là các sự kiện đã quan sát của người dùng. Nhãn là tập sản phẩm người đó mua trong ngày.

| Công trình | Cơ chế cần nắm | Cách vận dụng vào chuyên đề |
| --- | --- | --- |
| [TGN, Rossi và cộng sự, 2020](https://arxiv.org/abs/2006.10637) | Nút có bộ nhớ được cập nhật bằng thông điệp từ chuỗi sự kiện có timestamp. Giao thức của bài gốc dự đoán cạnh theo thời gian. | M0 dùng GRU duy trì trạng thái qua snapshot. TGN-style trong repo là baseline rút gọn với embedding đối tác tĩnh và cập nhật theo nhóm timestamp. |
| [TGAT, Xu và cộng sự, 2020](https://arxiv.org/abs/2002.07962) | Biểu diễn nút tại một mốc thời gian được tổng hợp từ láng giềng thời gian bằng attention và mã hóa thời gian chức năng. | M0 dùng độ trễ đến cuối snapshot, mã hóa bằng Time2Vec rồi đưa vào phép tính điểm attention theo hành vi. |
| [DIF-SR, Xie và cộng sự, 2022](https://arxiv.org/abs/2204.11046) | Tính attention riêng cho ID sản phẩm và thông tin phụ, rồi kết hợp điểm attention. | Đặt câu hỏi tách kênh trước khi tổng hợp. M0 hợp nhất thông điệp theo hành vi bằng Behavior Attention. Đối chứng tách điểm ID và danh mục là hướng thử tiếp. |
| [DGSR, Zhang và cộng sự, 2021](https://arxiv.org/abs/2104.07368) | Nối các chuỗi của nhiều người dùng qua đồ thị động để khai thác tín hiệu cộng tác khi dự đoán tương tác tiếp theo. | M0 truyền tin trên đồ thị hai phía trong mỗi snapshot. Bộ đọc trực tiếp tiền tố của người khác qua sản phẩm chung là hướng thử tiếp. |

## Câu hỏi nghiên cứu

- **RQ1.** Bao nhiêu đích mua nằm trong danh mục Train và tỷ lệ đó thay đổi thế nào giữa Validation và Test?
- **RQ2.** Với cùng cohort, lịch chia và danh mục ứng viên, M0 đạt NDCG@20, Recall@20 và HR@20 thế nào so với LightGCN, TGN-style và MBGCN rút gọn?
- **RQ3.** Khi xếp hạng ở đầu ngày, hệ thống có chỉ dùng các snapshot đã kết thúc trước mốc dự đoán và tái hiện được Top-K sau khi nạp checkpoint không?

Bốn dòng khảo sát tóm tắt cơ chế từ hai báo cáo tiến độ TGN/TGAT và DIF-SR/DGSR của nhóm. Các bài gốc có nhiệm vụ, tập đích và cách chọn ứng viên riêng. Chuyên đề dùng số liệu thực nghiệm của cùng giao thức để so sánh mô hình.
