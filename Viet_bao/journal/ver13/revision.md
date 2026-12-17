# Nguồn biên tập ver13

Các số sau dấu @ là chỉ số đoạn trong Word ver12, tính từ 0, ngoài bảng. Đoạn không đánh dấu kế thừa bản gốc. Tên hình trong đoạn mới dùng số ver13.

@0
Phối hợp các thao tác chuyển hướng liên tiếp
cho robot vi sai trong kho bằng PSTMO

@1
PSTMO for Coordinating Successive Turns of Differential-Drive Robots in Warehouses

@4
Hai đường cong khả thi tại hai góc rẽ liên tiếp vẫn có thể chồng lấn trên đoạn đường nối chúng. Bài báo đề xuất PSTMO (Path Smoothing and Turning-Maneuver Optimization) để phân bổ chiều dài đoạn đường này cho từng thao tác chuyển hướng của robot vi sai. PSTMO xét cả chuyển tiếp Bézier bậc năm và quay tại chỗ, kiểm tra hình bao, giới hạn chuyển động và so sánh thời gian dự đoán trên cùng một đoạn đường. Quy hoạch động chọn chuỗi có tổng chi phí nhỏ nhất trong tập phương án tương thích đã sàng lọc. Thử nghiệm trong ROS 2 Jazzy/Nav2/Gazebo gồm 125 lượt khảo sát năm phương án và 250 lượt so sánh lặp với Constrained Smoother. Tính đều theo 25 nhóm tuyến–bộ lập kế hoạch trên 118 cặp cùng đạt, PSTMO giảm thời gian thực thi từ 47,237 xuống 44,380 s và giảm căn trung bình bình phương sai số bám đường (RMSE) từ 25,695 xuống 22,710 mm. Trong 18 nhóm cùng giảm hai chỉ số, 11 nhóm có khoảng hở tham chiếu nhỏ hơn. PSTMO đạt 121/125 lượt và Constrained đạt 122/125. Kết quả cho thấy có thể rút ngắn thời gian di chuyển trong kho mô phỏng khi giữ nguyên bộ điều khiển, song cần kiểm tra khoảng hở và độ chính xác dừng trên từng tuyến.

@5
Từ khóa — Robot vi sai, hậu xử lý đường đi, chuyển hướng liên tiếp, đường cong Bézier, quy hoạch động, điều hướng trong kho.

@6
I. GIỚI THIỆU

@7
Một robot rời lối giữa hai dãy kệ, đi qua hành lang ngang rồi rẽ vào lối tiếp theo. Nếu robot thoát khỏi góc rẽ thứ nhất quá muộn, nó có thể đã đi qua điểm cần bắt đầu rẽ ở góc thứ hai. Cả hai đường cong đều có thể nằm trong vùng trống và thỏa giới hạn chuyển động khi xét riêng. Khó khăn nằm ở phần đường mà hai thao tác cùng cần sử dụng.

@8
Hình 1 minh họa tình huống này bằng dữ liệu của tuyến R01. Trên cạnh dài 0,860 m, mỗi góc có một phương án cắt 0,800 m. Nếu ghép hai phương án ấy, điểm bắt đầu chuyển tiếp thứ hai nằm trước điểm kết thúc chuyển tiếp thứ nhất tới 0,740 m. PSTMO chọn hai phần cắt ngắn hơn, mỗi phần 0,405 m. Robot có thể đi qua cả hai góc theo hai đường cong nối bằng một đoạn thẳng dài 0,050 m.

@figure1
Hình 1. Phần cạnh chung mà hai chuyển tiếp sử dụng tại hai góc đầu của R01, Theta*, lần lặp 1. Các đoạn màu biểu diễn chiều dài cắt dọc theo cạnh sau tiền xử lý. Phương án phía trên minh họa một cặp không thể ghép, phía dưới là lựa chọn của PSTMO. Số liệu làm tròn đến milimét.

@9
A. Quyết định chuyển hướng sau khi lập đường

@10
Với một robot trong kho, thời gian chuyển lối và độ chính xác bám đường có thể đo trực tiếp trên từng hành trình. Năng suất của cả đội xe còn phụ thuộc vào điều phối và tổ chức vận chuyển [1], [2]. Nghiên cứu này xét quyết định ở cấp một robot khi bộ lập kế hoạch đã xác định đường đi. Hai yếu tố chi phối quyết định đó là hình dạng đường đầu vào [3] và mức thay đổi hình học mà không gian xung quanh cho phép [4].

@10a
Dijkstra [5], A* [6] và Theta* [7] có thể tạo các chuỗi cạnh khác nhau cho cùng một nhiệm vụ. Một số phương pháp đã xét động học trong quá trình tìm đường, như cách tiếp cận của Dolgov và cộng sự [8] và một số bộ lập kế hoạch thuộc họ Smac [9]. Khi đường đã có, robot vi sai vẫn có thể đi theo một đường cong hoặc dừng và quay tại đỉnh. Lựa chọn thứ nhất cần chiều dài ở cả hai phía của góc. Lựa chọn thứ hai dành phần chiều dài đó cho các góc lân cận nhưng cần đủ chỗ để thân xe xoay và đủ thời gian để dừng, quay rồi tăng tốc trở lại.

@11
B. Từ một chuyển tiếp trơn đến một chuỗi khả thi

@12
Piazzi và cộng sự [10] xây dựng họ spline bậc năm G² với bốn tham số hình dạng để nội suy vị trí, hướng tiếp tuyến và độ cong ở hai đầu. Với bài toán nối hai đoạn thẳng, PSTMO khai thác điều kiện độ cong biên bằng không để giới hạn số biến cần tìm tại mỗi góc. Tính liên tục hình học G² tại mối nối khác với liên tục C² theo tham số trong phương pháp Bézier bậc ba từng đoạn của Phan Gia Luan và Nguyen Truong Thinh [11]. Cả hai khái niệm đều cần được phân biệt với đáp ứng theo thời gian của robot.

@13
Đối với robot vi sai, Brezak và Petrović [12] dùng cặp clothoid để làm trơn đường gấp khúc, giới hạn phần cắt và độ lệch khỏi đỉnh, đồng thời xét va chạm và khả thi chuyển động. Công trình còn xử lý việc nối từ trạng thái có độ cong ban đầu khác không và kiểm chứng trên robot. Trong tình huống ở Hình 1, rút ngắn phần cắt tại một góc có thể giúp giữ được đường cong ở góc kế tiếp. Giá trị của một phương án vì thế phụ thuộc vào các phương án ở hai bên.

@14
Phạm vi của kiểm tra không gian cũng ảnh hưởng đến cách sử dụng kết quả. Pan và cộng sự [13] kết hợp liên tục độ cong với kiểm tra va chạm liên tục. Andrei và cộng sự [14] giới hạn các đoạn Bézier trong miền đa diện an toàn. PSTMO kiểm tra hình bao có hướng của robot tại các tư thế lấy mẫu trên bản đồ chi phí. Cách kiểm tra này áp dụng được cho cả đường cong lẫn quay tại chỗ, với độ phân giải hữu hạn.

@15
C. Biến quyết định và vai trò của thời gian

@16
Các phương pháp hậu xử lý khác nhau ở đại lượng mà chúng cho phép thay đổi. Elastic Bands [15] biến dạng đường trong quá trình điều khiển. Richardson và Olson [16] tách bước tăng khoảng hở khỏi bước tìm đường ngắn. Andreasson và cộng sự chuyển kế hoạch rời rạc thành quỹ đạo có thể thực thi [17] và làm trơn trong không gian trạng thái [18]. GRIPS [19] kết hợp gradient với hàm nối phù hợp chuyển động. CHOMP [20] và STOMP [21] cập nhật quỹ đạo bằng các cơ chế tối ưu khác nhau. Với xe kiểu ô tô, Zhu và cộng sự [22] luân phiên tối ưu hình dạng và vận tốc.

@17
Đưa thời gian vào bài toán làm thay đổi cả biến quyết định lẫn ý nghĩa của nghiệm. Timed Elastic Band [23] và phương pháp tối ưu trên các lớp tôpô [24] xét thời gian trong quá trình tối ưu quỹ đạo. Zhang và cộng sự [25] xét nhiều dạng chuyển động của robot vi sai. Benko Loknar và cộng sự [26] tìm quỹ đạo thời gian nhỏ nhất trên đường Bézier dưới giới hạn vận tốc, gia tốc và độ giật. PSTMO dùng thời gian dự đoán để trả lời một câu hỏi hẹp hơn ở từng góc. Trên cùng một đoạn đường và với cùng vận tốc ở hai biên, đi theo đường cong có đủ nhanh để thay thế thao tác dừng và quay hay không?

@18
Trong môi trường kho, Blažič và cộng sự [27] nối các điểm trung gian bằng Bézier bậc ba. Hướng và độ cong tại điểm nối có thể được tối ưu trên toàn đường, kể cả khi có điểm dừng bắt buộc. Trong ví dụ ở Mục 4.1 của [27], bước điều chỉnh hình dạng dùng tích phân bình phương độ cong và hình phạt ra ngoài hành lang. Bước tiếp theo xây dựng hồ sơ vận tốc dưới giới hạn vận tốc và miền gia tốc tiếp tuyến–hướng tâm dạng elip.

@19
PSTMO giữ các đỉnh của đường sau tiền xử lý làm mốc. Tại mỗi mốc, thuật toán chọn một trong số hữu hạn các thao tác và xác định phần chiều dài mà thao tác đó sử dụng. Nhờ vậy, khi xét hai góc kề nhau, chỉ cần biết hai chiều dài cắt và độ dài cạnh chung để kiểm tra khả năng ghép về mặt chiều dài.

@20
Sự khác biệt này cũng thể hiện trong cách dùng quy hoạch động (DP). Choi [28] dùng DP chọn chuỗi điểm trong hành lang, sau đó làm trơn đường gấp khúc bằng Bézier và xác định hồ sơ vận tốc. Trong PSTMO, mỗi trạng thái đã là một phương án chuyển hướng được kiểm tra tại một đỉnh. Một cạnh của đồ thị DP biểu thị khả năng ghép hai phương án liên tiếp.

@21
Đối chứng lặp trong nghiên cứu là Constrained Smoother của Nav2 [29]. Bộ tối ưu này cho phép đặt trọng số cho độ trơn, độ cong, độ lệch khỏi đường gốc và chi phí vật cản. Trong cấu hình khảo sát, trọng số độ cong và độ lệch khỏi đường gốc đều bằng không. Mục III-A nêu các tham số để xác định rõ phạm vi so sánh.

@22
D. Câu hỏi nghiên cứu

@23
Khi giữ nguyên đường đầu vào và bộ điều khiển, lựa chọn phối hợp các thao tác chuyển hướng có giúp robot hoàn thành hành trình sớm hơn và bám đường chính xác hơn trên cùng một nhiệm vụ hay không? Câu hỏi đi kèm là robot còn bao nhiêu khoảng hở trên đường tham chiếu và dừng cách đích bao xa.

@24
Ảnh hưởng của đường khởi tạo đã được khảo sát với Timed Elastic Band [30]. Để tách khác biệt đầu vào khỏi khác biệt giữa các phương án hậu xử lý, chúng tôi ghép cặp các lượt có cùng đường gốc và giữ nguyên cấu hình Regulated Pure Pursuit (RPP) [31]. RPP tự xác định lệnh vận tốc từ đường tham chiếu. Vì thế, phép đo thời gian hoàn thành kiểm tra liệu lợi ích dự kiến khi thiết kế đường có xuất hiện khi robot thực sự bám đường trong mô phỏng hay không.

@25
-

@26
E. Đóng góp của nghiên cứu

@27
Về phương pháp, chúng tôi xây dựng đồ thị trong đó chuyển tiếp Bézier và quay tại chỗ cùng tham gia một quyết định về cách sử dụng cạnh chung. So sánh trên cùng cửa sổ chuyển động giúp tính cả thời gian tiến đến và rời đỉnh. Ràng buộc cạnh chung sau đó loại những cặp không thể ghép trước khi DP chọn chuỗi có tổng chi phí nhỏ nhất. Nhờ biểu diễn này, một góc có thể nhường chiều dài cho góc kế tiếp mà vẫn giữ được chuyển động tiến ở cả hai góc.

@28
Về thực nghiệm, chúng tôi đối chiếu các quyết định bên trong thuật toán với kết quả vòng kín trên năm tuyến và năm bộ lập kế hoạch. Nhật ký cho biết ràng buộc cạnh chung thực sự loại bao nhiêu cặp phương án. Dữ liệu thực thi cho biết ở bao nhiêu đầu vào thời gian và sai số bám cùng giảm. Hai phép đo này phân biệt tác dụng hình học của ràng buộc với lợi ích thực thi của toàn bộ PSTMO.

@29
Phần II trình bày cách xây dựng và giải bài toán lựa chọn chuỗi. Phần III đối chiếu năm phương án, kiểm tra tính lặp lại và phân tích những trường hợp lợi ích đi kèm giảm khoảng hở hoặc sai số dừng lớn hơn. Phần IV tổng kết điều kiện áp dụng.

@30
II. PHỐI HỢP CHUYỂN HƯỚNG TRÊN CẠNH CHUNG

@31
A. Đầu vào và quyết định tại mỗi góc

@32
PSTMO nhận đường gấp khúc từ bộ lập kế hoạch toàn cục, bản đồ chi phí, hình chiếu bằng của robot và các giới hạn chuyển động. Đường biên của hình chiếu bằng được gọi là đường bao robot. Đầu ra của PSTMO là chuỗi tư thế tham chiếu mà bộ điều khiển Nav2 có thể sử dụng trực tiếp. Việc thay đổi cách chuyển hướng vì thế diễn ra giữa bước lập đường và bước điều khiển.

@37
B. Chuyển tiếp Bézier nối hai đoạn thẳng với độ liên tục G²

@55
D. So sánh đi theo đường cong với dừng và quay

@65
Ba bước trên giải quyết ba quyết định khác nhau. Với mỗi chiều dài cắt, Eκ xác định hình dạng được giữ lại. Thời gian dự đoán xác định những chuyển tiếp đủ điều kiện tham gia lựa chọn chuỗi. Chi phí J, tính khi đánh giá ứng viên trên cửa sổ chung, cho phép xếp hạng các chuỗi sau khi lọc. Một chuyển tiếp có Eκ thấp nhất tại góc vẫn có thể nhường chỗ cho một chuyển tiếp ngắn hơn để hai góc ghép được với nhau.

@66
E. Phân bổ chiều dài cạnh chung bằng quy hoạch động

@67
Trở lại Hình 1, phần chiều dài có thể dùng cho hai chuyển tiếp là 0,860 − 0,050 = 0,810 m. Nếu giữ phần cắt 0,800 m ở góc đầu, góc sau chỉ còn 0,010 m, thấp hơn ngưỡng cắt tối thiểu 0,020 m. Hai phần cắt 0,405 m cho phép giữ cả hai chuyển tiếp. Ví dụ này cho thấy vì sao cần lưu nhiều phương án tại mỗi góc cho đến khi xét được góc kế tiếp.

@67a
Theo nguyên lý tối ưu của quy hoạch động [41], với mỗi phương án tại góc hiện tại, ta chỉ cần giữ chuỗi có chi phí thấp nhất dẫn tới phương án đó. Mọi chuỗi kết thúc ở cùng trạng thái đều dành lại cùng một chiều dài cho góc tiếp theo và có cùng tập lựa chọn tiếp nối.

@71
Các đỉnh có độ đổi hướng dưới 5° đi vào đồ thị dưới dạng trạng thái cố định có phần cắt và chi phí bằng không. Robot đi qua đỉnh mà không nhận yêu cầu quay tại chỗ. Trạng thái DP không chứa vận tốc dọc toàn tuyến, nên truy hồi (7) chỉ tối ưu tổng chi phí trên đồ thị hữu hạn sau sàng lọc.

@74
III. ĐÁNH GIÁ KHẢ NĂNG THỰC THI TRONG KHO

@77
Kiến trúc mô-đun của Nav2 [42] và ROS 2 [43] cho phép thay đổi tầng hậu xử lý mà vẫn giữ nguyên bộ điều khiển. Chúng tôi khai thác đặc điểm này để khảo sát ba khía cạnh của cùng một hành trình. Đường tham chiếu cho biết robot được dẫn đi đâu. Quỹ đạo do Gazebo ghi lại cho biết robot đã đi như thế nào. Trạng thái khi dừng xác định robot có hoàn thành nhiệm vụ hay không.

@106
Ma trận khảo sát gồm 125 lượt trên năm tuyến, năm bộ lập kế hoạch và năm phương án, mỗi tổ hợp chạy một lần. R01 sử dụng dữ liệu thu tháng 8/2026, R02–R05 sử dụng dữ liệu tháng 10/2026. Chúng tôi đối chiếu mã băm của đường gốc trong từng nhóm để xác nhận các phương án có cùng đầu vào hình học. Hình và chỉ số của mỗi lượt được lấy từ cùng bản ghi thực thi.

@107
Các Mục III-B đến III-F lần lượt xem xét tác động tại giao cắt, trên hành trình dài, ở chuỗi góc chữ U, khi đổi hướng tiếp cận và trên tuyến ngắn. Mỗi giá trị trung bình theo tuyến mô tả năm đầu vào khác nhau hoặc tập con hoàn thành được nêu trong bảng. Mục III-G ghép cặp theo đầu vào để so sánh từng phương án với PSTMO.

@109a
Chúng tôi bổ sung hai phân tích mô tả từ dữ liệu đã ghi. Với từng lượt PSTMO trong bộ lặp, tại mỗi cặp góc liền kề, số cách ghép trước kiểm tra là tích số trạng thái của hai góc. Lấy tổng các tích đó trừ số cạnh tương thích trong nhật ký sẽ cho số cặp bị loại. Với các chỉ số thực thi, chúng tôi đếm các nhóm có cả thời gian và RMSE trung bình cùng giảm, rồi kiểm tra chiều thay đổi khoảng hở trong chính các nhóm đó. Đây là hai phân tích thăm dò.

@126
B. R01. Rút ngắn thời gian qua giao cắt và thay đổi khoảng hở

@128
R01 đưa robot từ lối dọc tại x = −2 m qua hành lang ngang đến lối dọc tại x = 2 m. Các đoạn ngắn gần giao cắt khiến hai góc kề nhau có thể cùng cần phần lớn chiều dài của một cạnh. Hình 1 lấy ví dụ từ bộ lặp trên tuyến này. Các bảng dưới đây dùng ma trận khảo sát một lượt.

@136
Cả 25 lượt R01 đều hoàn thành (Bảng V). Qua cùng giao cắt, thời gian trung bình giảm từ 43,21 s với Constrained xuống 39,74 s với PSTMO, trong khi RMSE giảm từ 24,4 xuống 21,9 mm. So với Simple, chênh lệch thời gian nhỏ hơn, từ 41,49 xuống 39,74 s. Đường gốc và Savitzky–Golay lần lượt cần 43,50 và 42,88 s.

@147
Để đánh giá ý nghĩa của 3,47 s tiết kiệm được so với Constrained, cần đặt hai đường vào cùng hành lang. Khoảng hở nhỏ nhất trung bình giảm từ 23,5 xuống 15,7 cm. Phần chênh 7,8 cm này thuộc về hình bao trên đường tham chiếu. Một ứng dụng cần giữ khoảng cách cố định với kệ phải kiểm tra từng đường trước khi chọn theo thời gian.

@150
C. R02. Tuyến chéo dài có thời gian ngắn hơn nhưng RMSE cao hơn

@159
2) Mức giảm thời gian và sai số bám đường

@160
Trên R02, PSTMO đạt 55,39 s, nhanh hơn Constrained 3,67 s và Simple 1,01 s. Đường gốc và Savitzky–Golay lần lượt cần 59,57 và 58,37 s. Kết quả về bám đường lại đảo thứ tự của PSTMO so với các đối chứng.

@161
RMSE của PSTMO là 24,2 mm, cao hơn đường gốc (21,3 mm), Simple (21,1 mm), Savitzky–Golay (19,9 mm) và Constrained (21,7 mm). Dù tích phân bình phương độ cong tham chiếu của PSTMO chỉ bằng 2,48 m⁻¹, sai số bám đường vẫn cao nhất trong năm phương án. R02 cho thấy vì sao cần đo sai số dưới bộ điều khiển thay vì chọn phương án chỉ theo độ cong.

@172
Với mục tiêu đi hết tuyến trong thời gian ngắn, trung bình theo tuyến nghiêng về PSTMO. Với mục tiêu bám sát đường nhất, Savitzky–Golay có RMSE trung bình thấp nhất trên R02. Kết quả của từng bộ lập kế hoạch ở Hình 9 cho phép kiểm tra liệu lựa chọn đó có còn phù hợp khi đã biết đường đầu vào hay không.

@174
D. R03. Khả năng ghép các góc chữ U và độ chính xác khi dừng

@179
Hình 10 cho thấy các chuyển tiếp nối tiếp nhau trên đường chữ U của Theta*. Đây là trường hợp cần phân biệt hai điều kiện. Các chuyển tiếp phải ghép được trong phần đường hữu hạn giữa các góc. Sau khi đi qua chuỗi góc, robot còn phải dừng đúng tư thế đích. Hai điều kiện được đánh giá riêng dưới đây.

@198
E. R04. Bám đường khi đổi hướng tiếp cận

@208
R04 là tuyến có chênh lệch RMSE trung bình lớn nhất giữa PSTMO và Constrained trong ma trận khảo sát. Cả hai đều đạt 5/5 lượt. RMSE giảm từ 30,9 xuống 24,4 mm và thời gian giảm từ 50,83 xuống 47,71 s. Simple đạt 49,06 s và 28,4 mm. Kết quả này khác với R02, dù cả hai nhiệm vụ đều đi chéo qua kho.

@222
F. R05. Chuyển hướng trên tuyến ngắn và khả năng hoàn thành

@230
Trên R05, mức chênh thời gian giữa PSTMO (37,69 s) và Simple (38,25 s) chỉ còn 0,56 s. Đường gốc, Savitzky–Golay và Constrained lần lượt cần 40,27, 40,02 và 39,33 s. Cả 25 lượt khảo sát đều đạt. Trong bộ lặp, năm lượt trên chính tuyến này kết thúc trước đích (Mục III-I). Một lượt cho mỗi đầu vào có thể bỏ sót rủi ro đó.

@245
G. Hiệu quả so với bốn đối chứng trên cùng đường đầu vào

@247
Trong 125 lượt khảo sát, 123 lượt hoàn thành. PSTMO có thời gian, RMSE và tích phân bình phương độ cong tham chiếu trung bình thấp nhất trong Bảng XV. Tuy nhiên, hai lượt không đạt thuộc hai phương án khác nhau. Vì vậy, Bảng XVI so sánh trên cùng các đầu vào mà cả hai phương án đều đạt.

@253
Đối chứng gần PSTMO nhất về thời gian là Simple. Trên 24 cặp cùng hoàn thành, PSTMO rút ngắn trung bình 1,207 s so với Simple và 3,009 s so với Constrained. Chênh lệch so với đường gốc là 3,328 s trên 23 cặp. Bảng XVI cho thấy việc chọn đối chứng ảnh hưởng trực tiếp tới độ lớn của lợi ích quan sát được.

@257
PSTMO nhanh hơn đường gốc ở 21/23 cặp, Simple ở 14/24, Savitzky–Golay ở 23/24 và Constrained ở 21/24. Số cặp có RMSE thấp hơn tương ứng là 12/23, 14/24, 15/24 và 17/24. Trong khi PSTMO thường rút ngắn thời gian so với đường gốc, lợi ích bổ sung khi hệ thống đã dùng Simple phụ thuộc nhiều hơn vào đường đầu vào. So sánh lặp với Simple vì thế là bước cần thiết để đánh giá giá trị của việc thay thế bộ làm trơn này.

@289
H. Từ lựa chọn tại góc đến hiệu quả thực thi khi lặp lại

@290
1) Ràng buộc cạnh chung loại những phương án nào?

@290a
Trong 125 lượt PSTMO của bộ lặp, nhật ký ghi nhận tổng cộng 2.005 trạng thái. Trước khi kiểm tra cạnh chung, có 4.730 cặp trạng thái ở các góc liền kề. Trong đó, 3.165 cặp tương thích và 1.565 cặp (33,1%) không thể ghép. Cả 125 lượt đều có ít nhất một cặp bị loại. Như vậy, nếu chỉ kiểm tra từng góc, tập phương án vẫn chứa những tổ hợp không thể thực hiện theo thứ tự dọc đường như ở Hình 1.

@290b
Các con số trên đếm cách ghép cục bộ, kể cả ở những đầu vào lặp lại. Chúng không cho biết một thuật toán tham lam sẽ chọn sai bao nhiêu lần. Nhật ký của các chuỗi được chọn ghi nhận tổng cộng 680 chuyển tiếp G². Chỉ 5 trong 125 lượt có thao tác quay tại chỗ, với tổng số 10 thao tác. Đây là quyết định trên đường tham chiếu. Muốn xác định riêng tác động của DP hoặc quay tại chỗ đến thời gian thực thi cần thay từng thành phần trên cùng tập đầu vào.

@290h
2) So sánh ghép cặp trên từng nhóm tuyến và bộ lập kế hoạch

@295
3) Thời gian, sai số bám và độ cong quỹ đạo thực thi

@299
Khi cho mỗi nhóm cùng trọng số như trong (9), thời gian trung bình của Constrained là 47,237 s và của PSTMO là 44,380 s. RMSE tương ứng là 25,695 và 22,710 mm. Theo Bảng XXI, mức giảm lần lượt là 2,857 s và 2,985 mm. Tích phân bình phương độ cong của quỹ đạo thực thi cũng giảm 1,038 m⁻¹. Cả ba khoảng tin cậy đều nằm dưới không và các giá trị p sau hiệu chỉnh Holm đều nhỏ hơn 0,05.

@300
Hình 18 cho thấy thời gian giảm ở 24/25 nhóm, RMSE giảm ở 19/25 nhóm và Eκ,exec giảm ở 24/25 nhóm. Những con số riêng lẻ này chưa cho biết robot có đi nhanh hơn và bám sát hơn trên cùng một đầu vào hay không. Để trả lời, chúng tôi đối chiếu từng cặp chênh lệch thời gian và RMSE theo nhóm sau khi xem xét các chỉ số bổ sung trong Bảng XXII.

@306
Khoảng hở tham chiếu giảm trung bình 35,161 mm, sai số vị trí cuối tăng 3,380 mm và thời lượng hậu xử lý tăng 71,220 ms theo đồng hồ mô phỏng (Bảng XXII). Quãng đường thực thi chỉ giảm 0,089 m. Hai chênh lệch về quãng đường và thời gian được đo trên cùng các cặp, nhưng dữ liệu chưa tách được ảnh hưởng của chiều dài đường, các lần giảm tốc và quá trình dừng. Mức giảm 0,078 m/s³ của phân vị 95% độ giật cũng chưa cho biết độ rung của tải hàng.

@307h
4) Khi nào robot vừa đến sớm hơn vừa bám đường tốt hơn?

@307a
Trong Hình 19, mỗi điểm biểu diễn một đầu vào. Có 18/25 nhóm cùng giảm thời gian và RMSE. Sáu nhóm giảm thời gian nhưng tăng RMSE. Nhóm còn lại, R05 với Theta*, giảm RMSE 1,971 mm nhưng tăng thời gian 0,662 s. Các số đếm chỉ xét chiều thay đổi, kể cả khi chênh lệch nhỏ.

@figure19
Hình 19. Thay đổi đồng thời thời gian và RMSE khi dùng PSTMO thay Constrained. Mỗi điểm biểu diễn một nhóm trong (9). Các điểm bên trái trục đứng và dưới trục ngang cùng giảm hai chỉ số. Ký hiệu phân biệt chiều thay đổi của khoảng hở nhỏ nhất trên đường tham chiếu.

@307b
Ngay trong 18 nhóm cùng cải thiện, khoảng hở tham chiếu giảm ở 11 nhóm, tăng ở 5 nhóm và giữ nguyên ở 2 nhóm. Trên cùng tuyến R01, NavFn A* và NavFn Dijkstra đều cho thời gian và RMSE thấp hơn khi dùng PSTMO. Tuy nhiên, khoảng hở tăng 50 mm với A* và giảm khoảng 150 mm với Dijkstra. Do đó, một quyết định áp dụng theo tuyến còn cần xét bộ lập kế hoạch đang tạo đường cho tuyến đó.

@307c
Các số đếm trên là mô tả bổ sung sau khi quan sát dữ liệu. Chúng không ước lượng xác suất đồng thời cải thiện trên một bản đồ mới. Hơn nữa, chênh lệch theo nhóm chỉ dùng các cặp cùng đạt. Việc loại những cặp kết thúc trước đích có thể làm kết quả nghiêng về các nhiệm vụ dễ hoàn thành hơn.

@321
3) Ý nghĩa đối với lựa chọn phương án trong kho

@321a
Với một tuyến vận chuyển lặp lại, có thể dùng phép so sánh ở Hình 19 sau khi kiểm tra các yêu cầu bắt buộc của tuyến. Trước hết cần đo khoảng hở khi robot chuyển động và sai số khi dừng tại vị trí giao nhận. Trong số các phương án đáp ứng hai yêu cầu này, thời gian hoàn thành và RMSE cho biết lợi ích của thay đổi tầng hậu xử lý. Thứ tự đánh giá đó đặc biệt quan trọng tại giao cắt, nơi một đường đi nhanh hơn có thể đưa thân xe đến gần kệ hơn.

@321b
R05 minh họa một điều kiện khác. Khi một lượt kết thúc trước đích, chi phí phục hồi có thể ảnh hưởng đến lựa chọn phương án nhiều hơn chênh lệch thời gian của các lượt thành công. Cần đo cả thời gian xử lý sự cố và thời gian thực hiện lại nhiệm vụ trước khi dùng kết quả để tính năng suất vận chuyển.

@321h
4) Giới hạn suy luận

@326
IV. KẾT LUẬN

@327
Hai góc rẽ liên tiếp đặt ra một quyết định chung về cách sử dụng đoạn đường giữa chúng. PSTMO biểu diễn quyết định đó bằng các trạng thái chuyển hướng và điều kiện ghép theo chiều dài cắt. Nhờ vậy, robot có thể giữ chuyển động tiến qua cả hai góc bằng cách rút ngắn từng chuyển tiếp, hoặc dành chỗ cho góc kế tiếp bằng một thao tác quay tại chỗ khi hình bao cho phép. Trong bộ kiểm chứng lặp, ràng buộc này loại 1.565 trong 4.730 cặp trạng thái liền kề.

@328
Với cùng đường đầu vào và cấu hình điều khiển, PSTMO giảm trung bình 2,857 s thời gian thực thi, 2,985 mm RMSE và 1,038 m⁻¹ tích phân bình phương độ cong quỹ đạo so với Constrained. Kết quả dựa trên 118 cặp cùng đạt, tính đều theo 25 nhóm tuyến–bộ lập kế hoạch. Có 18 nhóm vừa đến đích sớm hơn vừa bám đường sát hơn. Đây là lợi ích quan sát được của toàn bộ phương pháp trong mô phỏng.

@329
Đối với một tuyến kho cụ thể, điểm quyết định là phần khoảng hở còn lại khi đạt lợi ích đó. Trong 18 nhóm trên, 11 nhóm có khoảng hở tham chiếu nhỏ hơn. Tính trên cả 25 nhóm, sai số vị trí cuối tăng trung bình 3,380 mm và thời lượng hậu xử lý tăng 71,220 ms. Số lượt đạt là 121/125 với PSTMO và 122/125 với Constrained. Vì vậy, kết quả ủng hộ việc đánh giá PSTMO trên các tuyến cần rút ngắn thời gian di chuyển, với điều kiện kiểm tra riêng khoảng hở, độ chính xác giao nhận và khả năng phục hồi khi nhiệm vụ thất bại.

@330
Bước tiếp theo là so sánh DP với lựa chọn cục bộ trên cùng tập ứng viên và kiểm tra riêng vai trò của quay tại chỗ. Simple cần được đưa vào thí nghiệm lặp vì có thời gian gần PSTMO nhất trong ma trận khảo sát. Kiểm chứng trên nhiều bản đồ và robot thực, với phép đo khoảng hở khi di chuyển và thời gian phục hồi, sẽ cho phép đánh giá liệu mức tiết kiệm trên các lượt cùng đạt có còn duy trì trong một chu kỳ vận chuyển đầy đủ hay không.
