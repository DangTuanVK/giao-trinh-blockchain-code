// Chaincode "lohang": truy xuất nguồn gốc lô hàng, giá để trong tập dữ liệu
// riêng tư giaRieng của Org1 và Org2. Chạy dạng dịch vụ (ccaas).
package main

import (
	"bytes"
	"crypto/sha256"
	"encoding/json"
	"fmt"
	"os"
	"strings"
	"time"

	"github.com/hyperledger/fabric-chaincode-go/v2/pkg/statebased"
	"github.com/hyperledger/fabric-chaincode-go/v2/shim"
	"github.com/hyperledger/fabric-protos-go-apiv2/msp"
	pb "github.com/hyperledger/fabric-protos-go-apiv2/peer"
	"google.golang.org/protobuf/proto"
)

const tapGia = "giaRieng"

// Lo là bản ghi công khai của một lô hàng trên kênh.
type Lo struct {
	Ma      string `json:"ma"`
	SanPham string `json:"sanPham"`
	Chu     string `json:"chu"`
}

type stub = shim.ChaincodeStubInterface

// toChuc trả về định danh MSP của bên ký đề xuất giao dịch.
func toChuc(s stub) (string, error) {
	b, err := s.GetCreator()
	if err != nil {
		return "", err
	}
	id := &msp.SerializedIdentity{}
	err = proto.Unmarshal(b, id)
	return id.Mspid, err
}

func docLo(s stub, ma string) (*Lo, error) {
	b, err := s.GetState(ma)
	if err != nil {
		return nil, err
	}
	if b == nil {
		return nil, fmt.Errorf("không có lô %s", ma)
	}
	lo := &Lo{}
	return lo, json.Unmarshal(b, lo)
}

func ghiLo(s stub, lo *Lo) error {
	b, err := json.Marshal(lo)
	if err != nil {
		return err
	}
	return s.PutState(lo.Ma, b)
}

// taoLo ghi một lô mới, chủ là tổ chức của bên gọi.
func taoLo(s stub, a []string) (string, error) {
	cu, err := s.GetState(a[0]) // khóa vào tập đọc: hai lệnh tạo trùng xung đột
	if err != nil {
		return "", err
	}
	if cu != nil {
		return "", fmt.Errorf("lô %s đã tồn tại", a[0])
	}
	chu, err := toChuc(s)
	if err != nil {
		return "", err
	}
	return "đã tạo " + a[0], ghiLo(s, &Lo{a[0], a[1], chu})
}

// chuyenLo đổi chủ của lô; chỉ tổ chức đang giữ lô được gọi.
func chuyenLo(s stub, a []string) (string, error) {
	lo, err := docLo(s, a[0])
	if err != nil {
		return "", err
	}
	ben, err := toChuc(s)
	if err != nil {
		return "", err
	}
	if ben != lo.Chu {
		return "", fmt.Errorf("%s không phải chủ của lô %s", ben, lo.Ma)
	}
	lo.Chu = a[1]
	return ben + " -> " + a[1], ghiLo(s, lo)
}

func xemLo(s stub, a []string) (string, error) {
	b, err := s.GetState(a[0])
	return string(b), err
}

// lichSu liệt kê các chủ của lô, mới nhất trước.
func lichSu(s stub, a []string) (string, error) {
	it, err := s.GetHistoryForKey(a[0])
	if err != nil {
		return "", err
	}
	defer it.Close()
	var ra []string
	for it.HasNext() {
		m, err := it.Next()
		if err != nil {
			return "", err
		}
		lo := &Lo{}
		if err := json.Unmarshal(m.Value, lo); err != nil {
			return "", err
		}
		ra = append(ra, lo.Chu)
	}
	return strings.Join(ra, " <- "), nil
}

// datGia ghi giá vào tập dữ liệu riêng tư. Giá và muối đi qua trường
// transient nên không nằm trong đối số được ghi lên khối.
func datGia(s stub, a []string) (string, error) {
	t, err := s.GetTransient()
	if err != nil {
		return "", err
	}
	gia, ok := t["gia"]
	if !ok {
		return "", fmt.Errorf("thiếu trường transient gia")
	}
	return "đã ghi giá riêng tư", s.PutPrivateData(tapGia, a[0], gia)
}

func xemGia(s stub, a []string) (string, error) {
	b, err := s.GetPrivateData(tapGia, a[0])
	return string(b), err
}

// kiemGia so mã băm trên sổ cái với mã băm của giá do bên gọi đưa ra; peer
// ngoài tập dữ liệu cũng chạy được vì mã băm có ở mọi peer của kênh.
func kiemGia(s stub, a []string) (string, error) {
	t, err := s.GetTransient()
	if err != nil {
		return "", err
	}
	tren, err := s.GetPrivateDataHash(tapGia, a[0])
	if err != nil {
		return "", err
	}
	duoc := sha256.Sum256(t["gia"])
	return fmt.Sprintf("mã băm %x..., khớp: %t", tren[:8],
		bytes.Equal(tren, duoc[:])), nil
}

// ghiGio CỐ Ý không tất định: mỗi peer đọc đồng hồ của riêng mình.
func ghiGio(s stub, a []string) (string, error) {
	gio := time.Now().Format(time.RFC3339Nano)
	return gio, s.PutState("gio~"+a[0], []byte(gio))
}

// demLo đếm các lô bằng truy vấn khoảng và ghi lại tổng.
func demLo(s stub, a []string) (string, error) {
	it, err := s.GetStateByRange("LO", "LP")
	if err != nil {
		return "", err
	}
	defer it.Close()
	n := 0
	for ; it.HasNext(); n++ {
		if _, err := it.Next(); err != nil {
			return "", err
		}
	}
	tong := fmt.Sprint(n)
	return "có " + tong + " lô", s.PutState("tong~"+a[0], []byte(tong))
}

// khoaLo gắn cho lô một chính sách riêng: chủ hiện tại phải chứng thực.
func khoaLo(s stub, a []string) (string, error) {
	lo, err := docLo(s, a[0])
	if err != nil {
		return "", err
	}
	cs, err := statebased.NewStateEP(nil)
	if err != nil {
		return "", err
	}
	if err := cs.AddOrgs(statebased.RoleTypePeer, lo.Chu); err != nil {
		return "", err
	}
	b, err := cs.Policy()
	if err != nil {
		return "", err
	}
	return "sửa " + a[0] + " cần " + lo.Chu, s.SetStateValidationParameter(a[0], b)
}

var bang = map[string]struct {
	soDoi int
	ham   func(stub, []string) (string, error)
}{
	"TaoLo": {2, taoLo}, "ChuyenLo": {2, chuyenLo}, "XemLo": {1, xemLo},
	"LichSu": {1, lichSu}, "DatGia": {1, datGia}, "XemGia": {1, xemGia},
	"KiemGia": {1, kiemGia}, "GhiGio": {1, ghiGio},
	"DemLo": {1, demLo}, "KhoaLo": {1, khoaLo},
}

type loHang struct{}

func (loHang) Init(stub) *pb.Response { return shim.Success(nil) }

func (loHang) Invoke(s stub) *pb.Response {
	ten, a := s.GetFunctionAndParameters()
	h, ok := bang[ten]
	if !ok || len(a) != h.soDoi {
		return shim.Error("sai tên hàm hoặc số đối số: " + ten)
	}
	kq, err := h.ham(s, a)
	if err != nil {
		return shim.Error(err.Error())
	}
	return shim.Success([]byte(kq))
}

func main() {
	may := &shim.ChaincodeServer{
		CCID:     os.Getenv("CHAINCODE_ID"),
		Address:  os.Getenv("CHAINCODE_SERVER_ADDRESS"),
		CC:       loHang{},
		TLSProps: shim.TLSProperties{Disabled: true},
	}
	if err := may.Start(); err != nil {
		fmt.Fprintln(os.Stderr, "lỗi:", err)
		os.Exit(1)
	}
}
