"""Generate the v16 manuscript from the preserved v15 Word package and evidence."""
import csv,json,sys,re
from pathlib import Path
from statistics import fmean
from copy import deepcopy
from docx import Document
from docx.shared import Pt,Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from lxml import etree
from latex2mathml.converter import convert as latex_to_mathml
import mathml2omml
O=Path(__file__).resolve().parents[1]
E=O/'evidence'
sys.path.insert(0,str(O.parents[2]/'tools'))
import build_journal_full_v15 as charts
D=Document(next((O.parent/'ver15').glob('PSTMO*.docx')))
# Preserve the original bilingual title and explicit Vietnamese line break.
original=Document(O.parent/'ver12'/'PSTMO_JOURNAL_VER12_FULL_MANUSCRIPT.docx')
for target,source in zip(D.paragraphs[:2],original.paragraphs[:2]):
    target._p.getparent().replace(target._p,deepcopy(source._p))
p=D.paragraphs
rows=list(csv.DictReader((E/'archive.csv').open()))
assert len(rows)==375 and len(D.tables)==23
def write(q,s,model=None):
    props=(model or q).runs[0]._r.rPr
    q.clear()
    for j,x in enumerate(re.split(r'_\{([^{}]+)\}',s)):
        if not x:continue
        r=q.add_run(x)
        if props is not None:r._r.insert(0,deepcopy(props))
        if j%2:r.font.subscript=True
    return q
def sub(i,s):return write(p[i],s)
def add(i,s):
    q=p[i].insert_paragraph_before()
    q._p.insert(0,deepcopy(p[7]._p.pPr))
    return write(q,s,p[7])
def drop(i):
    q=p[i]._p
    q.getparent().remove(q)
# Reuse v5's editable OMML builder with the v15 paragraph geometry.
COL=(595.3-2*45.35-18)/72/2
def equation(doc, text, n):
    # Real editable Office Math fractions, scripts, radicals and operators.
    from docx.enum.text import WD_TAB_ALIGNMENT
    lines=text.split(' || ')
    for i,line in enumerate(lines):
        p=doc.add_paragraph(style='Scientific Equation')
        p.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.tab_stops.add_tab_stop(Pt(14.4),WD_TAB_ALIGNMENT.CLEAR)
        p.paragraph_format.tab_stops.add_tab_stop(Inches(COL/2),WD_TAB_ALIGNMENT.CENTER)
        p.paragraph_format.tab_stops.add_tab_stop(Inches(COL),WD_TAB_ALIGNMENT.RIGHT)
        p.paragraph_format.keep_together=True;p.paragraph_format.keep_with_next=i<len(lines)-1
        p.paragraph_format.space_before=Pt(3 if i==0 else 0)
        p.paragraph_format.space_after=Pt(6 if i==len(lines)-1 else 2)
        omml=mathml2omml.convert(latex_to_mathml(line))
        omml=omml.replace('<m:oMath>', '<m:oMath xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">',1)
        om=etree.fromstring(omml.encode())
        # mathml2omml omits the mandatory degree slot on square roots.
        # Add it explicitly for consistent Word and LibreOffice import.
        for rad in om.iter(qn('m:rad')):
            pr=OxmlElement('m:radPr');hide=OxmlElement('m:degHide');hide.set(qn('m:val'),'1');pr.append(hide)
            rad.insert(0,pr);rad.insert(1,OxmlElement('m:deg'))
        for node in om.iter(qn('m:nary')):
            pr=node.find(qn('m:naryPr'))
            if pr is None:pr=OxmlElement('m:naryPr');node.insert(0,pr)
            for part in ['sub','sup']:
                e=node.find(qn('m:'+part))
                if e is None or not ''.join(e.itertext()).strip():
                    h=OxmlElement('m:'+part+'Hide');h.set(qn('m:val'),'1');pr.append(h)
        for r in om.iter(qn('m:r')):
            rp=OxmlElement('w:rPr');fonts=OxmlElement('w:rFonts')
            for key in ['ascii','hAnsi']:fonts.set(qn('w:'+key),'DejaVu Math TeX Gyre')
            rp.append(fonts);sz=OxmlElement('w:sz');sz.set(qn('w:val'),'18');rp.append(sz)
            r.insert(1 if r.find(qn('m:rPr')) is not None else 0,rp)
        p.add_run('\t');p._p.append(om)
        if i==len(lines)-1:p.add_run(f'\t({n})')
def eq(i,n,s):
    old=len(D.paragraphs)
    equation(D,s,n)
    for q in D.paragraphs[old:]:
        q._p.replace(q._p.pPr,deepcopy(p[60]._p.pPr))
        q.paragraph_format.keep_with_next='('+str(n)+')' not in q.text
        p[i]._p.addprevious(q._p)
for i,n in zip([41,42,48,53,60,63,70,122,298],[2,3,4,6,12,13,14,15,16]):
    t=p[i]._p.xpath('./w:r/w:t')[-1]
    t.text=re.sub(r'\(\d+\)',f'({n})',t.text)
# A stacked binomial coefficient must not appear as the fraction 5/j.
f=p[42]._p.xpath('.//m:f')[0]
pr=OxmlElement('m:fPr')
kind=OxmlElement('m:type');kind.set(qn('m:val'),'noBar')
pr.append(kind);f.insert(0,pr)
sub(4,'Hai chuyển tiếp khả thi khi xét riêng có thể chồng lấn trên cạnh chung của hai góc liên tiếp. Với robot vi sai, phần cạnh cần cho góc sau có thể được dành lại bằng cách thu ngắn đường cong hoặc dừng và quay ở góc trước. PSTMO (Path Smoothing and Turning-Maneuver Optimization) so sánh các thao tác trên cùng cửa sổ chuyển động rồi dùng quy hoạch động để chọn chuỗi có tổng chi phí nhỏ nhất trong tập rời rạc. Chúng tôi khảo sát 125 lượt và kiểm chứng lặp 250 lượt theo tiêu chí dừng qua ba vòng đọc trên năm tuyến kho với năm bộ lập kế hoạch trong Gazebo và Nav2. Trong bộ lặp, ràng buộc chiều dài loại 1.565/4.730 cặp trạng thái kề nhau (33,1%). Trên 118 cặp cùng hoàn thành trong 250 lượt lặp, tính đều theo 25 nhóm đầu vào, PSTMO giảm trung bình 2,857 s thời gian thực thi (6,05%) và 2,985 mm sai số bám căn quân phương (11,62%) so với Constrained Smoother. Đổi lại, khoảng hở tham chiếu giảm 35,161 mm, sai số đích tăng 3,381 mm và thời lượng hậu xử lý tăng 71,220 ms. PSTMO hoàn thành 121/125 lượt, Constrained hoàn thành 122/125 lượt.')
sub(17,'Nếu cho phép dịch chuyển các điểm trên đường, thao tác chuyển hướng có thể xuất hiện như kết quả của biến dạng hình học [15], [16], tìm kiếm trong không gian trạng thái [17]–[19] hoặc tối ưu quỹ đạo [20], [21]. Khi cần giữ các lối đã chọn và khai thác khả năng quay tại chỗ, một biến quyết định trực tiếp hơn là chiều dài dành cho mỗi thao tác. Biến này còn quyết định phần đường khả dụng ở góc kế tiếp.')
sub(18,'Hình dạng và vận tốc có thể được tối ưu luân phiên [22] hoặc gắn với các khoảng thời gian ngay trong biểu diễn quỹ đạo [23], [24]. Các công trình về nhiều dạng chuyển động của robot vi sai [25] và tối ưu thời gian trên đường Bézier dưới giới hạn độ giật [26] cho thấy tầm quan trọng của việc xác định rõ trạng thái biên. Ở đây, thời gian chỉ dùng để quyết định liệu một đường cong có đủ lợi thế so với dừng và quay giữa cùng hai mốc hay không.')
sub(20,'Khi hai góc cùng cần một đoạn ngắn, tối ưu hình dạng tại từng góc còn để ngỏ quyết định nhường chiều dài cho bên nào. PSTMO giữ các đỉnh sau tiền xử lý làm mốc và xét đồng thời loại thao tác, phần cắt và khả năng nối với thao tác kế tiếp. Điều này cho phép so sánh trực tiếp hai cách sử dụng cùng một đoạn đường.')
sub(24,'RQ1. Ràng buộc cạnh chung loại bao nhiêu cách ghép và việc phối hợp cả chuỗi đem lại lợi ích gì so với chia đều chiều dài hoặc chọn lần lượt từng góc?')
add(25,'RQ2. Với cùng đường đầu vào và bộ điều khiển, thời gian thực thi và sai số bám đường thay đổi thế nào khi dùng PSTMO?')
add(25,'RQ3. Những thay đổi đó đi kèm đánh đổi nào về khoảng hở, sai số đích, thời lượng hậu xử lý và tỷ lệ hoàn thành?')
sub(27,'Thứ nhất, chúng tôi biểu diễn chuyển tiếp tiến và quay tại chỗ bằng cùng hai đại lượng gồm chi phí cục bộ và phần cạnh sử dụng. Một cửa sổ chung cho phép tính cả thời gian tiến đến và rời đỉnh khi so sánh hai loại thao tác.')
sub(28,'Thứ hai, chúng tôi xây dựng đồ thị phân lớp để phân bổ chiều dài cho cả chuỗi. Phát lại cùng tập phương án với ba quy tắc lựa chọn cho phép tách giá trị của việc tối ưu chuỗi khỏi tác dụng của bước sinh chiều dài cắt.')
sub(29,'Thứ ba, chúng tôi đánh giá toàn bộ phương pháp trong vòng kín, ghép từng lượt theo đường gốc và đối chiếu quyết định trên đường tham chiếu với chuyển động ghi nhận trong mô phỏng.')
sub(32,'PSTMO nhận chuỗi tư thế Q của bộ lập kế hoạch, bản đồ chi phí, hình bao robot và các giới hạn chuyển động. Sau tiền xử lý, đường gấp khúc có n đỉnh trong C₁,…,Cₙ. Gọi Lᵢ là chiều dài cạnh từ Cᵢ đến Cᵢ₊₁ và m là đoạn dự phòng. Tại Cᵢ, chọn trạng thái kᵢ trong tập Sᵢ. Mỗi trạng thái xác định loại thao tác, hình dạng nếu có, phần cắt dᵢ trên mỗi cạnh kề và chi phí Jᵢ.')
eq(33,1,r'\min_{k_i\in S_i}\sum_{i=1}^{n}J_i(k_i), || d_i(k_i)+d_{i+1}(k_{i+1})+m\le L_i,\quad 1\le i<n.')
sub(33,'Trong biểu thức (1), quay tại chỗ và đi qua đỉnh đều dùng phần cắt bằng không. Một chuyển tiếp tiến phải dành chiều dài trên cả hai cạnh. Nghiệm được ghép thành chuỗi tư thế hình học cho RPP (Hình 1). Hồ sơ thời gian dùng để xét từng phương án. Bộ điều khiển tự xác định vận tốc khi bám đường.')
sub(36,'Tiền xử lý loại các điểm trùng liên tiếp, rút gọn theo độ lệch và xử lý dao động cục bộ. Đoạn thay thế phải qua kiểm tra hình bao. Dù tắt bước rút gọn riêng theo đường nhìn, hình học đưa vào (1) vẫn có thể khác Q. So sánh vòng kín do đó bao gồm cả ảnh hưởng của tiền xử lý.')
sub(38,'Tại mỗi đầu mút, ta ấn định vị trí, đạo hàm bậc nhất dọc cạnh và đạo hàm bậc hai bằng không. Sáu điều kiện vectơ này xác định duy nhất một đa thức bậc không quá năm. Cơ sở Bernstein [32] cho phép áp đặt chúng trực tiếp trên sáu điểm điều khiển, thay vì ghép thêm các nhịp spline [33], [34]. Ta không giả thiết đường cong có tính chất Pythagorean-hodograph [35].')
sub(39,'Gọi u và w là vectơ đơn vị hướng vào và ra khỏi đỉnh C, có góc hướng θ_{A} và θ_{B} (Hình 2). Đặt A = C − du, B = C + dw. Chiều dài cắt d xác định hai mối nối, còn q = αd xác định khoảng cách giữa các điểm điều khiển kề đầu mút. Thay đổi α trong (0, 0,5] làm thay đổi hình dạng ở cùng d. Biến t trong (3) là tham số hình học.')
add(44,'Đường cong còn chính quy ở bên trong. Bốn cạnh ngoài của đa giác điều khiển song song cùng chiều với u hoặc w. Cạnh giữa bằng d(1 − 2α)(u + w). Khi hai hướng không đối nhau, các cạnh ngoài có hình chiếu dương lên u + w, còn cạnh giữa có hình chiếu không âm. Do r′ là năm lần tổ hợp Bernstein bậc bốn của các cạnh này, hình chiếu của nó dương cả khi α = 0,5.')
sub(46,'Với cùng góc đổi hướng, tập trung phần lớn độ cong trên một cung ngắn làm tăng tích phân bình phương độ cong. Tiêu chí này phạt cả đỉnh cong lớn lẫn độ dài đoạn cong, bổ sung cho giới hạn cục bộ [36].')
sub(47,'Trong biểu thức (4), dấu phẩy trên chỉ đạo hàm theo t và s là chiều dài cung. Tại các mẫu Bézier, thuật toán kiểm tra đạo hàm, tính hữu hạn và chiều cong rồi tích phân hình thang theo dây cung. Đại lượng E_{κ} có đơn vị m⁻¹ và chỉ mô tả hình học.')
sub(50,'Với hai bánh chủ động cách nhau b [37], v là trung bình vận tốc dài hai bánh và ω là hiệu vận tốc phải trừ trái chia cho b. Trên cung tiến, ω = vκ và gia tốc ngang có độ lớn v²|κ|. Khác với các mô hình có chặn bán kính quay [38]–[40], robot có thể đổi hướng ngay cả khi v = 0.')
eq(51,5,r'v_L=v(1-b\kappa/2),\qquad v_R=v(1+b\kappa/2).')
sub(51,'Điều kiện hai bánh không đảo chiều trên cung tiến đòi hỏi cả hai hệ số trong (5) không âm. Bốn chặn ở (6) lần lượt đến từ tốc độ thân xe, tốc độ góc, gia tốc ngang và tốc độ bánh ngoài. Trên đoạn thẳng, hai chặn chứa |κ| ở mẫu số được bỏ qua.')
sub(54,'Trên bản đồ chi phí, tâm phải có chi phí không quá 252. Thuật toán còn xét đường bao và các ô bên trong hình bao có hướng, loại vật cản gây va chạm và ô chưa biết. Vùng tăng chi phí quanh vật cản tác động khác nhau ở tâm và biên. Nội suy cả vị trí lẫn góc hướng giúp kiểm tra các khoảng nối và vùng quét khi xoay, song vẫn để lại khoảng giữa các mẫu chưa được kiểm chứng liên tục.')
sub(57,'Gọi ℓ₋, ℓ₊ là chiều dài cạnh vào và ra. Với cạnh nối trực tiếp điểm đầu hoặc đích, đặt h(ℓ) = ℓ. Trên cạnh chung, h(ℓ) = max(0, ℓ − m)/2. Hai phần cắt ưu tiên và tương thích lần lượt là')
eq(58,7,r'd_{p}=\min(d_{\max},\ell_{-},\ell_{+}), || d_{c}=\min(d_{p},h(\ell_{-}),h(\ell_{+})).')
add(58,'Giá trị dưới 0,02 m bị loại. Hai phần cắt chỉ được phân biệt đến độ phân giải 0,01 m, bằng nửa giá trị nhỏ hơn giữa bước kiểm tra và kích thước ô. Cách chia đôi bảo lưu chỗ cho góc bên kia khi cả hai đều dùng phần cắt tương thích. Nó chưa quyết định bên nào được dùng nhiều hơn một nửa.')
sub(59,'Mỗi hình dạng đại diện được nối thêm đoạn thẳng ở hai phía để phủ cùng cửa sổ, tính từ điểm cách đỉnh D ở cạnh vào đến điểm cách đỉnh D ở cạnh ra. D là phần cắt lớn nhất trong các đại diện. Nhờ đó chuyển tiếp có phần cắt ngắn vẫn phải trả thời gian đi qua phần thẳng còn lại.')
add(60,'Gọi Δs là độ dài dây cung giữa hai mẫu liên tiếp j và j + 1. Với a và g là độ lớn gia tốc và giảm tốc dọc, ba lượt quét xuôi–ngược hạ các chặn vận tốc theo (8). Tổng các Δt trên cửa sổ là thời gian chuyển tiếp dự đoán.')
eq(60,8,r'v_{j+1}^2\le v_j^2+2a\Delta s,\quad v_j^2\le v_{j+1}^2+2g\Delta s, || \Delta t=\frac{2\Delta s}{v_j+v_{j+1}},\quad A_j=\frac{|\Delta(v\kappa)|}{\Delta t}.')
add(60,'Với đoạn dài dương, mã lịch sử loại tổng tốc độ không quá 10⁻¹⁰ m/s. Nếu A_{j} vượt giới hạn A với dung sai tương đối 10⁻⁶, cả hai chặn ở đoạn đó được nhân với giá trị lớn hơn giữa 0,1 và 0,995√(A/A_{j}). Sau tối đa 40 vòng, hồ sơ được quét lại và bị loại nếu còn vượt A quá 10⁻⁴ theo tỷ lệ.')
add(60,'Từ tốc độ cực đại trên đường thẳng V, thuật toán hạ riêng chặn vào và ra đến giá trị nhỏ nhất đạt được trong các hồ sơ hợp lệ. Quá trình dừng khi cả hai thay đổi không quá 10⁻⁸ m/s hoặc sau 40 vòng. Hồ sơ tính lại phải khớp hai vận tốc biên chung v₋ và v₊ trong 10⁻⁶ m/s.')
add(60,'Khi dừng và quay, mỗi chặng thẳng dài D có vận tốc đầu x và cuối y. Nếu đủ chiều dài để nối hai vận tốc này, tốc độ đỉnh z và thời gian tₛ được tính từ hai pha tăng, giảm tốc và phần chạy đều còn lại ℓ₀.')
eq(60,9,r'z=\min\left(V,\sqrt{\frac{2agD+gx^2+ay^2}{a+g}}\right), || \ell_0=D-\frac{z^2-x^2}{2a}-\frac{z^2-y^2}{2g}, || t_s(x,y)=\frac{z-x}{a}+\frac{z-y}{g}+\frac{\ell_0}{z}.')
add(60,'Với góc quay φ = |Δθ| và chặn tốc độ góc W, đặt Ω = min(W, √(Aφ)). Hồ sơ góc xuất phát và kết thúc ở tốc độ không. Khi φ ≤ W²/A, phần quay đều triệt tiêu. Mô hình không cộng thời gian chờ riêng tại đỉnh.')
eq(60,10,r't_r=2\Omega/A+(\varphi-\Omega^2/A)/\Omega.')
eq(60,11,r'T_p=t_s(v_{-},0)+t_r+t_s(0,v_{+}).')
add(60,'Trong cấu hình này, W = 0,80 rad/s thỏa cả giới hạn vận tốc bánh. Nếu không có đại diện, thuật toán xét riêng thời gian quay tại đỉnh. Gọi T_{min} là thời gian chuyển tiếp hữu hạn nhỏ nhất. Khi hình bao cho phép quay, chỉ mở nhánh chuyển tiếp nếu')
sub(61,'Với nhánh đã mở, thời gian mỗi phương án được giữ không vượt min(T_{min} + S, T_{p} − δ_{T}) cộng dung sai 10⁻¹⁰ s. Nếu không thể quay, chỉ cần có hồ sơ hữu hạn và áp chặn T_{min} + S. Như vậy δ_{T} = 0,15 s đặt mức lợi thế để mở nhánh, còn S = 10 s giới hạn mức chậm hơn đại diện nhanh nhất.')
sub(62,'Sau sàng lọc, đặt ρ_{c} = min(1, c_{max}/252) với c_{max} là chi phí bản đồ lớn nhất ghi nhận tại tâm hoặc biên khi xét chuyển tiếp. Tương tự, ρ_{ω} = min(1, ω_{peak}/ω_{max}) đo mức dùng giới hạn tốc độ góc trên cửa sổ. Tỷ số ρ_{E} = E_{κ}/(E_{κ} + E_{scale}) bằng 0,5 khi E_{κ} = E_{scale} = 1 m⁻¹. Ba tỷ số không thứ nguyên cho chi phí')
sub(64,'Trọng số kinh nghiệm trong (13) dành ưu tiên lớn nhất cho độ cong, vốn đã chi phối bước chọn α. Chi phí bản đồ và tốc độ góc phân biệt thêm các phương án cùng qua bộ lọc. Dùng tỷ số bão hòa giúp cùng một phương án giữ nguyên điểm khi tập cạnh tranh thay đổi.')
sub(65,'Khi nhánh tiến mở, mỗi chuyển tiếp có J < 1 với E_{κ} hữu hạn trong mô hình toán học. Thao tác quay khả thi nhận chi phí quy ước 1, nên ở riêng góc đó đường cong được ưu tiên. Trên cả chuỗi, quay có thể giải phóng đủ chiều dài để giảm tổng chi phí. Khi nhánh tiến đóng, quay khả thi nhận điểm 0 vì không còn đối thủ ở góc này.')
sub(69,'Với tập tiền nhiệm Aᵢ(k) thỏa (1), đặt F₁(k) = J₁(k) và lấy cực tiểu của tập rỗng bằng +∞. Chi phí nhỏ nhất kết thúc ở k được tính theo')
sub(71,'Nếu một tiền tố đắt hơn dẫn tới cùng k, thay nó bằng tiền tố tốt nhất không đổi bất kỳ điều kiện nối nào về sau. Quy nạp theo lớp do đó cho nghiệm cực tiểu của (1). Truy vết từ trạng thái hữu hạn tốt nhất ở lớp cuối khôi phục chuỗi. Trong dung sai 10⁻¹², mã ưu tiên ít lần quay hơn rồi theo thứ tự trạng thái.')
sub(72,'Với Kᵢ = |Sᵢ|, thời gian xét các cặp là O(∑Kᵢ₋₁Kᵢ) và bộ nhớ truy vết là O(∑Kᵢ). Điểm đi qua có một trạng thái cố định chi phí 0. Vận tốc không nằm trong trạng thái, vì chi phí đã được ấn định trên cửa sổ cục bộ. Nếu bổ sung ràng buộc vận tốc xuyên nhiều góc, lập luận thay tiền tố phải được xét lại.')
sub(73,'PSTMO ghép đoạn thẳng, đường cong và cặp tư thế cùng vị trí khác hướng tại chỗ quay. Hướng đầu được suy từ đường đi, còn hướng đích lấy từ yêu cầu. Đường ghép phải qua kiểm tra đầu mút, chuyển động cục bộ và hình bao tại cả các mối nối. Nếu kiểm tra cuối thất bại, thuật toán trả lỗi và không thử chuỗi đứng sau. Do đó thất bại chưa chứng minh mọi chuỗi đều bất khả thi.')
sub(81,'Hình 3. Hình bao danh nghĩa của robot vi sai. Hai vận tốc bánh v_{L} và v_{R} tạo vận tốc tiến v và vận tốc góc ω. Chiều dương ngược chiều kim đồng hồ.')
sub(82,'Trong Hình 3, O_{R} là trung điểm trục bánh, θ là góc từ trục x đến hướng tiến. Khoảng cách giữa hai vệt bánh bằng 2 × 0,1274 = 0,2548 m. Mô hình Gazebo dùng hệ số hiệu dụng 0,2834 m, hiệu chỉnh bằng bình phương tối thiểu có trọng số để mô tả chuyển động quay khi có nhiều điểm tiếp xúc. Với cùng v và ω, hai cách quy đổi làm vận tốc mỗi bánh lệch 0,0143|ω| m/s. Bảng XIX dùng kích thước hình học, nên chỉ báo vận tốc bánh tương đương.')
sub(86,'Bảng II tách các giới hạn mô hình khỏi thông số cơ khí trong Bảng I. Khoảng dự phòng m là giá trị lớn nhất giữa bước lấy mẫu đầu ra, hai lần bước kiểm tra và kích thước ô. Các ngưỡng thời gian, ngưỡng góc và trọng số là lựa chọn thiết kế cố định trước khi phát lại, chưa qua tối ưu trên tập hiệu chỉnh độc lập.')
sub(89,'Hình bao danh nghĩa 0,44 × 0,34 m được dùng cho phép đo khoảng hở. Trong cấu hình Nav2 tái lập, hình bao công bố trên bản đồ chi phí là 0,46 × 0,36 m sau khi cộng đệm 0,01 m mỗi phía. Hai phép kiểm tra vì thế khác nhau cả về kích thước lẫn quy tắc xử lý ô.')
sub(105,'Constrained là đối chứng tối ưu số tích hợp sẵn trong Nav2. Với trọng số độ cong và độ lệch khỏi đường gốc bằng không, bộ giải tập trung vào độ trơn và chi phí vật cản. Chênh lệch độ cong quan sát được có thể thay đổi nếu phạt trực tiếp độ cong. Simple cho phép đối chiếu với cách làm trơn ít tốn tính toán. Các cấu hình chưa được hiệu chỉnh với ngân sách tìm kiếm ngang nhau.')
sub(106,'5) Thiết kế thí nghiệm và kiểm soát đầu vào')
sub(109,'Để đo biến thiên thực thi trên từng đường, thí nghiệm chính lặp năm lần so sánh PSTMO với Constrained. Mỗi cặp cùng tuyến, bộ lập kế hoạch và số lần lặp phải có cùng mã băm đường gốc và cấu hình.')
sub(110,'Bộ lặp gồm 250 lượt, mỗi lượt khởi động mới hệ thống. Bốn tiến trình dùng các miền ROS và phân vùng Gazebo tách biệt trên cùng máy. Các lần lặp không thay đổi có chủ đích hạt giống ngẫu nhiên. Phát lại ngoại tuyến dùng 25 đường phân biệt của thiết kế này để giữ nguyên tiền xử lý, tập trạng thái, hàm chi phí và kiểm tra cuối khi đổi quy tắc chọn chuỗi.')
add(112,'Hai thí nghiệm bổ sung kiểm tra khả năng cạnh tranh của Simple và ảnh hưởng của quy tắc chọn chuỗi. Thí nghiệm thứ nhất lặp năm lần với Simple trên từng tổ hợp tuyến và bộ lập kế hoạch. Thí nghiệm thứ hai thay riêng bộ chọn trong PSTMO, giữ nguyên các bước trước và sau lựa chọn. Mỗi phương án chỉ chạy một lần trên mỗi đầu vào được chọn. Chúng tôi phân tích riêng từng thí nghiệm.')
sub(113,'Một lượt đạt khi tác vụ thành công, sai số vị trí ≤ 0,10 m, sai số hướng ≤ 0,15 rad và cả ba vòng kiểm tra liên tiếp trong tối đa 3 s đều cho |v| ≤ 0,01 m/s, |ω| ≤ 0,02 rad/s. Ba vòng có thể đọc lại cùng một trạng thái. Tiêu chí này chỉ xác nhận vận tốc thấp tại thời điểm kiểm tra, chưa xác nhận dừng bền vững qua ba mẫu có dấu thời gian khác nhau.')
add(114,'Riêng thí nghiệm thay bộ chọn yêu cầu ba mẫu trạng thái mới có dấu thời gian tăng sau khi kết thúc tác vụ. Vì bản ghi cũ kết thúc ngay sau vòng kiểm tra thứ ba, không thể suy ngược thời gian chờ theo tiêu chí mới.')
sub(121,'Với N vị trí xₖ trên quỹ đạo đã xử lý, gọi dist(xₖ, P) là khoảng cách nhỏ nhất đến các đoạn của đường tham chiếu P của từng phương án. Sai số bám căn quân phương (RMSE) trong (15) được tính theo không gian, nên không đo riêng sai số hướng khi quay tại chỗ.')
for i in (146,151,171,175,194,199,218,223,240,246):drop(i)
sub(259,'PSTMO nhanh hơn đường gốc ở 21/23 cặp, Simple ở 14/24, Savitzky–Golay ở 23/24 và Constrained ở 21/24. Số cặp có RMSE thấp hơn tương ứng là 12/23, 14/24, 15/24 và 17/24. Khi hệ thống đã dùng Simple, lợi ích của việc thay bộ làm trơn phụ thuộc rõ hơn vào đường đầu vào.')
extra=json.loads((E/'simple.json').read_text())
assert extra['simple']['success']==124 and extra['replacement']['success']==19
for k,n,t in [('historical_match',100,-1.443),('fresh_match',19,0.791)]:
    assert extra[k]['pairs']==n and round(extra[k]['T']['delta'],3)==t
add(260,'Khi lặp lại với Simple, 124/125 lượt đạt. Có 21 nhóm khớp đường gốc với dữ liệu PSTMO đã lưu. Trên 100 cặp cùng đạt, PSTMO giảm trung bình 1,443 s và 2,363 mm RMSE khi mỗi nhóm có trọng số bằng nhau. Do hai phương án chạy ở các đợt khác nhau, hiệu này còn chứa biến thiên giữa các đợt.')
add(260,'Ở bốn nhóm Theta* còn lại, đường gốc đã thay đổi nên chúng tôi chạy thêm 20 lượt PSTMO. Một lượt thiếu bản đồ chi phí trước khi làm trơn. Trên 19 cặp còn lại, PSTMO giảm RMSE trung bình 2,098 mm nhưng chậm hơn Simple 0,791 s. Khi mục tiêu là thời gian hoàn thành, kết quả ở nhóm này nghiêng về Simple.')
sub(290,'Cả 125 lượt đạt tiêu chí vận tốc ở ba vòng kiểm tra, kể cả hai lượt vượt dung sai vị trí. Không ghi nhận can thiệp của bộ giám sát hay mẫu hình bao va chạm trên đường tham chiếu. Đây là quan sát trên bản đồ tĩnh và các bản ghi lệnh, chưa xác định được khoảng hở nhỏ nhất khi robot thực sự di chuyển.')
sub(288,'τ là trung bình trên 25 lượt. “Dừng” đếm các lượt đạt tiêu chí vận tốc. Hai cột sau đếm các lần giám sát can thiệp và các mẫu hình bao va chạm trên đường tham chiếu, kể cả ở các lượt không đạt.')
sub(294,'Tỷ lệ 33,1% mô tả các cặp trạng thái, có tính lặp đầu vào. Trên 25 đường phân biệt, chọn độc lập phương án rẻ nhất ở mỗi góc gây 78 xung đột, phân bố trên cả 25 đường. Khi chọn lần lượt phương án rẻ nhất còn ghép được với tiền tố và dừng ngay khi không có lựa chọn, quy tắc tham lam chỉ hoàn tất 4/25 đường.')
add(295,'Chia đều phần cạnh khả dụng cho hai đầu rồi chọn phương án rẻ nhất trong hạn mức cho đủ 25 đường. DP cũng ghép được 25 đường, nhưng thay đổi 11 phần cắt trên 10 đường, giảm tổng điểm từ 52,635 xuống 50,104 và số dấu quay từ 5 xuống 2. Trên bốn đường mà quy tắc tham lam đi hết, tổng điểm tương ứng là 8,656 với tham lam và 5,526 với DP. Vét cạn 35.487 chuỗi tìm thấy 3.126 chuỗi tương thích và cùng cực tiểu với DP ở từng đầu vào.')
add(295,'Trong 3.398 lần xét hình dạng, 109 lần đòi hỏi đảo chiều bánh, 97 lần không hội tụ theo gia tốc góc và 3 lần bị loại do hình bao. Cả 260 đại diện đều qua cửa sổ chung và bộ lọc thời gian. Đặt δ_{T} = 0 giữ nguyên nghiệm, nhưng tăng lên 0,5 s đổi nghiệm trên ba đường. Vai trò thực tế của ngưỡng phụ thuộc miền tham số.')
add(295,'Bỏ phương án quay làm mất chuỗi trên R04 với NavFn A*. Đây cũng là đầu vào duy nhất chứa hai dấu quay. Lặp năm lần cho tổng cộng 10 dấu quay, 680 chuyển tiếp G² và 15 điểm đi qua trên toàn bộ 125 đường PSTMO. Các so sánh quy tắc lựa chọn ở trên là phát lại ngoại tuyến.')
pilot=json.loads((E/'pilot.json').read_text())
g=pilot['equal']
assert len(pilot['provisional'])==8 and g['paired_attempts']==19
for k,n,t,r in [('dp_minus',17,-.201,-.043),('changed',6,-.358,2.030),('same',11,-.115,-1.173)]:
    assert g[k]['pairs']==n and round(g[k]['T']['delta'],3)==t and round(1000*g[k]['tracking_rmse_m']['delta'],3)==r
add(295,'Thử nghiệm vòng kín dùng tiêu chí ba mẫu mới gồm 25 lượt DP, 25 lượt chia đều, bốn lượt tham lam trên các đầu vào ghép được và năm lượt Constrained, mỗi tuyến một lượt. Tám trong 59 bản ghi thiếu mã băm cấu hình do gián đoạn thu thập. Sau khi loại các cặp liên quan, 19 cặp DP và chia đều đủ thông tin, trong đó 17 cặp cùng đạt.')
add(295,'So với chia đều trên 17 cặp này, DP giảm thời gian trung bình 0,201 s và giảm RMSE 0,043 mm. Tuy nhiên, chỉ sáu cặp có chuỗi tọa độ tham chiếu khác nhau. Trong sáu cặp đó, thời gian giảm 0,358 s nhưng RMSE tăng 2,030 mm. Ngay cả ở 11 cặp trùng tọa độ, RMSE cũng chênh 1,173 mm. Giảm tổng chi phí ghép vì thế chưa cho phép dự đoán chiều thay đổi của sai số bám.')
sens=g['sensitivity_with_provisional']
assert sens['pairs']==23 and round(1000*sens['tracking_rmse_m']['delta'],3)==.422
add(295,'Nếu tính thêm các lượt chỉ xác nhận được đường gốc mà thiếu mã băm cấu hình, có 23 cặp cùng đạt và RMSE của DP cao hơn 0,422 mm. Việc đổi dấu khi mở rộng tập so sánh càng cho thấy chưa đủ bằng chứng về lợi ích riêng của DP đối với độ chính xác bám đường.')
add(295,'Cả bốn lượt tham lam đều đạt. Bộ điều khiển nhận chuỗi tọa độ khác với DP ở một trong bốn đầu vào này. Với một lần chạy cho mỗi phương án, biến thiên thực thi chưa tách được khỏi ảnh hưởng của quy tắc chọn chuỗi. Phân tích lặp tiếp theo đánh giá toàn bộ PSTMO so với Constrained theo tiêu chí ba vòng đọc.')
sub(296,'Trong 125 cặp cùng đầu vào, Constrained đạt 122 lượt và PSTMO đạt 121 lượt. Với mỗi nhóm tuyến–bộ lập kế hoạch b, R_{b} gồm các lần lặp mà cả hai đều đạt. Có 118 cặp như vậy. Gọi y_{P,br} và y_{C,br} là kết quả tại lần lặp r. Biểu thức (16) cho mỗi nhóm cùng trọng số bất kể số cặp còn lại.')
sub(304,'Thời gian trung bình theo (16) giảm từ 47,237 xuống 44,380 s (6,05%). RMSE giảm từ 25,695 xuống 22,710 mm (11,62%). Tích phân bình phương độ cong quỹ đạo giảm từ 3,231 xuống 2,193 m⁻¹. Ba khoảng tin cậy đều nằm dưới không (Bảng XXI). Khi bỏ lần lượt từng tuyến và tính lại trên 20 nhóm còn lại, cả ba chênh lệch trung bình vẫn âm.')
sub(311,'Khoảng hở tham chiếu giảm 35,161 mm, sai số vị trí cuối tăng 3,381 mm và thời lượng hậu xử lý tăng 71,220 ms theo đồng hồ mô phỏng (Bảng XXII). Quãng đường thực thi chỉ giảm 0,089 m. Trong 2,857 s chênh lệch thời gian, 2,706 s thuộc tác vụ điều hướng và 0,151 s thuộc khoảng chờ dừng.')
add(312,'Để khảo sát phần chênh lệch này, chúng tôi tích phân theo thời gian giữa các mẫu vận tốc mô phỏng, giữ giá trị ở đầu mỗi khoảng. Tốc độ tịnh tiến trung bình tăng từ 0,1803 lên 0,1895 m/s. Thời gian ở dải 0,10 đến dưới 0,25 m/s giảm 3,736 s, còn thời gian từ 0,25 m/s trở lên tăng 2,102 s. Thời gian có |ω| ≥ 0,10 rad/s giảm 1,989 s. Khoảng này giao với các dải tốc độ nên không thể cộng dồn.')
add(312,'Một đợt xoay được nhận diện khi |v| ≤ 0,01 m/s và |ω| ≥ 0,10 rad/s liên tục ít nhất 0,30 s. Không dấu nào trong 10 dấu quay có đợt xoay tương ứng trong bán kính 0,15 m. RPP có thể xoay theo sai lệch hướng hoặc bám điểm nhìn trước [31]. Cặp tư thế trùng vị trí trong đường hình học không lập lịch dừng cho bộ điều khiển. Mối liên hệ giữa phân bố vận tốc và thời gian vì vậy chưa xác định riêng tác động của DP.')
sub(322,'Trong khảo sát, PSTMO/Smac Hybrid tại R03 có sai số đích 0,102385 m và đường gốc/Theta* tại R04 có sai số 0,100234 m. Cả hai tác vụ đã báo hoàn tất và đạt tiêu chí vận tốc nhưng vượt ngưỡng vị trí 0,10 m. Các lượt này được tính vào tỷ lệ thất bại.')
sub(323,'Trong bộ lặp, hai lượt R04 ở lần thứ tư vượt ngưỡng. Sai số của PSTMO/Smac Hybrid là 0,101583 m và của Constrained/Theta* là 0,100332 m. Phần vượt lần lượt xấp xỉ 1,6 và 0,3 mm. Độ phân giải số của trạng thái mô phỏng không phản ánh độ chính xác định vị có thể đạt trên robot thực.')
sub(334,'Khảo sát dùng một bản đồ tĩnh, một robot mô phỏng và một cấu hình RPP. Các nhóm dùng chung tuyến hoặc bộ lập kế hoạch. Chưa kiểm soát hoàn toàn thứ tự chạy và tải máy. R01 trong khảo sát được thu ở đợt khác với R02–R05. Giao thức dừng theo vòng đọc cũng hạn chế khả năng suy ra thời điểm robot đã ổn định.')
sub(337,'Phát lại giữ nguyên đầu vào để kiểm tra vai trò của quy tắc chọn chuỗi. Thử nghiệm thay bộ chọn mới có một lượt trên mỗi đầu vào. Cần lặp lại với thứ tự chạy cân bằng và tách riêng ảnh hưởng của tiền xử lý và tìm hình dạng. Khoảng hở tham chiếu chưa phản ánh sai lệch định vị, rung tải hay biên an toàn cần thiết trên xe thực.')
sub(339,'Về khả năng ghép, chia đều đã đủ tạo chuỗi trên 25 đầu vào khảo sát. Lợi ích riêng của DP trong tập này là cho phép phân bổ không đều khi cách đó hạ tổng chi phí và giảm nhu cầu đánh dấu quay. Một đường mất nghiệm khi cấm quay cho thấy giá trị của việc giữ cả hai loại thao tác trong cùng đồ thị.')
sub(340,'Về thực thi, 18/25 nhóm vừa giảm thời gian vừa giảm RMSE so với Constrained. Chênh lệch thời gian tập trung ở giai đoạn điều hướng, đi kèm thời gian chạy ở tốc độ cao dài hơn. Kết quả vòng kín thuộc về toàn bộ quá trình tạo đường và bám đường trong mô phỏng.')
sub(341,'Về vận hành, 11 trong 18 nhóm cùng cải thiện có khoảng hở tham chiếu nhỏ hơn. Sai số đích và thời lượng hậu xử lý trung bình đều tăng, còn số lượt đạt chưa cho thấy ưu thế về độ tin cậy. Khi xét một tuyến kho, cần kiểm tra khoảng hở thực thi và dung sai giao nhận trước khi dùng thời gian trên các cặp cùng đạt để lựa chọn phương án.')
sub(342,'Thí nghiệm tiếp theo cần đo chuyển động trên nhiều bản đồ và robot thực, áp dụng tiêu chí ba mẫu mới cho toàn bộ đối chứng và tính cả thời gian phục hồi khi nhiệm vụ bị gián đoạn.')
sub(392,'[49] Nav2, “Smoother server implementation,” navigation2, release 1.3.14, nav2_smoother/src/nav2_smoother.cpp. [Online]. Available: https://github.com/ros-navigation/navigation2/blob/1.3.14/nav2_smoother/src/nav2_smoother.cpp. Accessed: Dec. 17, 2026.')
def cell(i,j,k,s):
    write(D.tables[i-1].cell(j,k).paragraphs[0],s)
m=rows[:125]
assert all(r['batch']=='matrix' for r in m)
for j,name in enumerate(['raw','simple','savitzky_golay','constrained','pstmo'],1):
    x=fmean(float(r['end'])*1000 for r in m if r['success']=='True' and r['method']==name)
    cell(18,j,3,format(x,'.1f').replace('.',','))
    print(name,x)
cell(22,4,1,'+3,381')
cell(22,4,2,'[+1,078; +5,649]')
cell(23,9,3,'0,100332')
charts.rows=lambda path:[dict(r,final_position_error_m=r['end']) for r in rows[125:]]
drawing=p[328]._p.xpath('.//w:drawing')[0]
drawing.getparent().replace(drawing,charts.errors().drawing)
D.core_properties.title=p[0].text.replace('\n',' ')
D.core_properties.subject='Nghiên cứu mô phỏng và phát lại trên đồ thị chuyển hướng'
D.core_properties.comments=''
D.save(O/'PSTMO_JOURNAL_VER16_FULL_MANUSCRIPT.docx')
