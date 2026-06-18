from abc import ABC, abstractmethod

class BaseAccount(ABC):
    bank_name = "Vietcombank"

    def __init__(self, balance, account_name, account_number):
        self.__balance = balance
        self.account_name = account_name   # dùng setter để chuẩn hóa
        self.account_number = account_number

    @property
    def balance(self):
        return self.__balance

    def _update_balance(self, new_balance):
        self.__balance = new_balance

    @property
    def account_name(self):
        return self._account_name

    @account_name.setter
    def account_name(self, value):
        clean_name = " ".join(value.strip().upper().split())
        self._account_name = clean_name

    @abstractmethod
    def deposit(self, amount):
        pass

    @abstractmethod
    def withdraw(self, amount):
        pass

    def __add__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance + other.balance

    def __lt__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance < other.balance

    @staticmethod
    def validate_account_number(account_number):
        """Kiểm tra số tài khoản phải đúng 10 chữ số."""
        return account_number.isdigit() and len(account_number) == 10

    @classmethod
    def update_bank_name(cls, new_name):
        """Cập nhật tên ngân hàng trên toàn hệ thống."""
        cls.bank_name = new_name

class SavingsAccount(BaseAccount):
    def __init__(self, balance, account_name, account_number, interest_rate):
        super().__init__(balance, account_name, account_number)
        self.interest_rate = interest_rate  # ví dụ: 0.06 = 6%

    def deposit(self, amount):
        if amount <= 0:
            print("Số tiền nạp phải lớn hơn 0.")
            return
        new_balance = self.balance + amount
        self._update_balance(new_balance)
        print(f"Nạp tiền thành công! Số dư mới: {new_balance:,} VND")

    def withdraw(self, amount):
        if amount <= 0:
            print("Số tiền rút phải lớn hơn 0.")
            return
        if amount > self.balance:
            print("Số dư không đủ để rút.")
            return
        penalty = amount * 0.02
        total_deduction = amount + penalty
        if total_deduction > self.balance:
            print("Số dư không đủ để rút kèm phí phạt.")
            return
        new_balance = self.balance - total_deduction
        self._update_balance(new_balance)
        print("Rút tiền thành công!")
        print(f"Số tiền rút: {amount:,} VND")
        print(f"Phí phạt rút trước hạn (2%): {int(penalty):,} VND")
        print(f"Số dư còn lại: {int(new_balance):,} VND")

    def apply_interest(self):
        """Áp dụng lãi suất năm lên số dư hiện tại."""
        interest_amount = self.balance * self.interest_rate
        new_balance = self.balance + interest_amount
        self._update_balance(new_balance)
        print("--- TÍNH LÃI ĐỊNH KỲ ---")
        print(f"Số dư trước tính lãi: {int(self.balance - interest_amount):,} VND")
        print(f"Lãi suất năm: {self.interest_rate * 100:.1f}%")
        print(f"Tiền lãi nhận được: +{int(interest_amount):,} VND")
        print(f"Số dư mới sau khi cộng lãi: {int(new_balance):,} VND")



class CreditAccount(BaseAccount):
    def __init__(self, balance, account_name, account_number, credit_limit):
        super().__init__(balance, account_name, account_number)
        self.credit_limit = credit_limit 

    def deposit(self, amount):
        if amount <= 0:
            print("Số tiền nạp phải lớn hơn 0.")
            return
        new_balance = self.balance + amount
        self._update_balance(new_balance)
        print(f"Nạp tiền thành công! Số dư mới: {int(new_balance):,} VND")

    def withdraw(self, amount):
        if amount <= 0:
            print("Số tiền rút phải lớn hơn 0.")
            return
        projected_balance = self.balance - amount
        if projected_balance < -self.credit_limit:
            print("Vượt quá hạn mức thấu chi cho phép.")
            return
        self._update_balance(projected_balance)
        print("Rút tiền thành công! (Sử dụng hạn mức thấu chi)")
        print(f"Số tiền rút: {int(amount):,} VND")
        print(f"Số dư hiện tại: {int(projected_balance):,} VND")

class DigitalPremiumMixin:
    def cashback_reward(self, amount):
        """Hoàn tiền 1% cho các giao dịch trực tuyến lớn hơn 5,000,000 VND."""
        if amount > 5_000_000:
            cashback = amount * 0.01
            if hasattr(self, "balance") and hasattr(self, "_update_balance"):
                new_balance = self.balance + cashback
                self._update_balance(new_balance)
            print(f"[Ưu đãi Premium]: Bạn được hoàn tiền 1% ({int(cashback):,} VND) vào tài khoản!")
        else:
            print("[Premium]: Giao dịch chưa đủ điều kiện hoàn tiền.")
class HybridAccount(SavingsAccount, DigitalPremiumMixin):
    """Tài khoản đa năng: vừa tiết kiệm vừa có ưu đãi Premium."""
class VNPayGateway:
    def execute_pay(self, account, amount):
        print(f"[Hệ thống VNPay]: Đang kết nối tới tài khoản {account.account_number}...")
        account.withdraw(amount)
        print("Xác thực thanh toán bằng Duck Typing thành công!")


class ViettelMoneyGateway:
    def execute_pay(self, account, amount):
        print(f"[Hệ thống Viettel Money]: Đang kết nối tới tài khoản {account.account_number}...")
        account.withdraw(amount)
        print("Thanh toán qua Viettel Money thành công!")


def process_payment(payment_gateway, account, amount):
    """Hàm toàn cục sử dụng Duck Typing."""
    try:
        payment_gateway.execute_pay(account, amount)
        print(f"Tài khoản đã thanh toán hóa đơn giá trị: {int(amount):,} VND.")
        print(f"Số dư mới: {int(account.balance):,} VND.")
    except AttributeError:
        print("Cổng thanh toán không hợp lệ hoặc chưa được tích hợp.")



accounts = []      
current_account = None

def open_account():
    global current_account, accounts

    print("--- CHỌN LOẠI TÀI KHOẢN ---")
    try:
        choice_type_account = int(input(
            "1. Savings Account (Tài khoản Tiết kiệm)\n"
            "2. Credit Account (Tài khoản Tín dụng)\n"
            "3. Hybrid Account (Tài khoản Đa năng)\n"
            "Chọn loại tài khoản (1-3): "
        ))
    except ValueError:
        print("Lựa chọn không hợp lệ.")
        return

    account_number = input("Nhập số tài khoản 10 chữ số: ")
    if not BaseAccount.validate_account_number(account_number):
        print("Số tài khoản không hợp lệ! Phải gồm đúng 10 chữ số.")
        return

    account_name = input("Nhập tên chủ tài khoản: ")
    try:
        initial_balance = float(input("Nhập số dư ban đầu: "))
    except ValueError:
        print("Số dư ban đầu phải là số.")
        return

    if choice_type_account == 1:
        try:
            interest_rate = float(input("Nhập lãi suất năm (ví dụ 0.05): "))
        except ValueError:
            print("Lãi suất phải là số.")
            return
        acc = SavingsAccount(initial_balance, account_name, account_number, interest_rate)
        print("\nMở tài khoản Tiết kiệm thành công!")
    elif choice_type_account == 2:
        try:
            credit_limit = float(input("Nhập hạn mức tín dụng (VD: 20000000): "))
        except ValueError:
            print("Hạn mức phải là số.")
            return
        acc = CreditAccount(initial_balance, account_name, account_number, credit_limit)
        print("\nMở tài khoản Tín dụng thành công!")
    elif choice_type_account == 3:
        try:
            interest_rate = float(input("Nhập lãi suất năm (ví dụ 0.05): "))
        except ValueError:
            print("Lãi suất phải là số.")
            return
        acc = HybridAccount(initial_balance, account_name, account_number, interest_rate)
        print("\nMở tài khoản Đa năng Hybrid thành công!")
    else:
        print("Lựa chọn loại tài khoản không hợp lệ.")
        return

    print(f"Chủ tài khoản: {acc.account_name}")
    accounts.append(acc)
    current_account = acc


def show_current_account_info():
    global current_account
    if current_account is None:
        print("Hệ thống chưa có thông tin tài khoản. Vui lòng mở tài khoản ở Chức năng 1 trước.")
        return

    print("--- THÔNG TIN TÀI KHOẢN HIỆN TẠI ---")
    print(f"Loại tài khoản: {type(current_account).__name__}")
    print(f"Ngân hàng: {current_account.bank_name}")
    print(f"Số tài khoản: {current_account.account_number}")
    print(f"Chủ tài khoản: {current_account.account_name}")
    print(f"Số dư: {int(current_account.balance):,} VND")
    if isinstance(current_account, SavingsAccount):
        print(f"Lãi suất: {current_account.interest_rate * 100:.1f}% / năm")
    if isinstance(current_account, CreditAccount):
        print(f"Hạn mức tín dụng: {int(current_account.credit_limit):,} VND")

    print("\n--- MRO (Method Resolution Order) ---")
    for cls in type(current_account).mro():
        print(cls.__name__)


def transaction_menu():
    global current_account
    if current_account is None:
        print("Hệ thống chưa có thông tin tài khoản. Vui lòng mở tài khoản ở Chức năng 1 trước.")
        return

    print("--- GIAO DỊCH NẠP / RÚT TIỀN ---")
    try:
        choice = int(input("1. Nạp tiền\n2. Rút tiền\nChọn giao dịch (1-2): "))
    except ValueError:
        print("Lựa chọn không hợp lệ.")
        return

    try:
        amount = float(input("Nhập số tiền: "))
    except ValueError:
        print("Số tiền phải là số.")
        return

    if choice == 1:
        current_account.deposit(amount)
        # Nếu là HybridAccount, kích hoạt cashback
        if isinstance(current_account, HybridAccount):
            current_account.cashback_reward(amount)
    elif choice == 2:
        current_account.withdraw(amount)
    else:
        print("Lựa chọn không hợp lệ.")


def apply_interest_menu():
    global current_account
    if current_account is None:
        print("Hệ thống chưa có thông tin tài khoản. Vui lòng mở tài khoản ở Chức năng 1 trước.")
        return

    if isinstance(current_account, SavingsAccount):
        current_account.apply_interest()
    else:
        print("Tài khoản hiện tại không hỗ trợ tính lãi (chỉ SavingsAccount hoặc HybridAccount).")


def overloading_menu():
    global current_account, accounts
    if current_account is None or len(accounts) < 2:
        print("Cần ít nhất 2 tài khoản trong hệ thống để so sánh/gộp.")
        return

    print("--- ĐỒNG BỘ & SO SÁNH TÀI KHOẢN (OPERATOR OVERLOADING) ---")
    print(f"Tài khoản hiện tại (A): {current_account.account_name} (Số dư: {int(current_account.balance):,} VND)")
    print("Danh sách tài khoản khác:")
    other_list = [acc for acc in accounts if acc is not current_account]
    for idx, acc in enumerate(other_list, start=1):
        print(f"{idx}. {acc.account_number} ({acc.account_name} - Số dư: {int(acc.balance):,} VND)")

    try:
        choice = int(input("Chọn tài khoản đối ứng (B) từ danh sách: "))
        other_acc = other_list[choice - 1]
    except (ValueError, IndexError):
        print("Lựa chọn không hợp lệ.")
        return

    # So sánh
    if current_account < other_acc:
        print("[Kết quả So sánh (__lt__)]: Số dư tài khoản A NHỎ HƠN số dư tài khoản B.")
    else:
        print("[Kết quả So sánh (__lt__)]: Số dư tài khoản A KHÔNG NHỎ HƠN số dư tài khoản B.")

    # Cộng gộp
    total = current_account + other_acc
    print(f"[Kết quả Tổng hợp (__add__)]: Tổng số tiền sở hữu của cả 2 tài khoản là: {int(total):,} VND.")


def payment_menu():
    global current_account
    if current_account is None:
        print("Hệ thống chưa có thông tin tài khoản. Vui lòng mở tài khoản ở Chức năng 1 trước.")
        return

    print("--- THANH TOÁN HÓA ĐƠN QUA CỔNG TRUNG GIAN ---")
    try:
        choice = int(input("1. Thanh toán qua VNPay\n2. Thanh toán qua Viettel Money\nChọn cổng thanh toán (1-2): "))
    except ValueError:
        print("Lựa chọn không hợp lệ.")
        return

    try:
        amount = float(input("Nhập số tiền hóa đơn: "))
    except ValueError:
        print("Số tiền phải là số.")
        return

    if choice == 1:
        gateway = VNPayGateway()
    elif choice == 2:
        gateway = ViettelMoneyGateway()
    else:
        print("Lựa chọn cổng thanh toán không hợp lệ.")
        return

    process_payment(gateway, current_account, amount)


def main():
    while True:
        try:
            choice = int(input(
                "\n===== VIETCOMBANK DIGIBANK PRO SIMULATOR =====\n"
                "1. Mở tài khoản mới (Chọn loại tài khoản)\n"
                "2. Xem thông tin & Kiểm tra thứ tự kế thừa (MRO)\n"
                "3. Giao dịch Nạp / Rút tiền & Tính điểm thưởng (Đa hình)\n"
                "4. Tích lũy / Áp dụng lãi suất định kỳ\n"
                "5. Kiểm tra tính năng gộp tài khoản & So sánh (Overloading)\n"
                "6. Thanh toán hóa đơn qua Cổng trung gian (Duck Typing)\n"
                "7. Thoát chương trình\n"
                "==============================================\n"
                "Chọn chức năng (1-7): "
            ))
        except ValueError:
            print("Lựa chọn không hợp lệ.")
            continue

        if choice == 1:
            open_account()
        elif choice == 2:
            show_current_account_info()
        elif choice == 3:
            transaction_menu()
        elif choice == 4:
            apply_interest_menu()
        elif choice == 5:
            overloading_menu()
        elif choice == 6:
            payment_menu()
        elif choice == 7:
            print("Cảm ơn đã trải nghiệm hệ thống Vietcombank Digibank Pro Simulator!")
            break
        else:
            print("Lựa chọn không hợp lệ.")


if __name__ == "__main__":
    # Edge Case 1: nếu cố tình khởi tạo BaseAccount trực tiếp, Python sẽ báo TypeError
    # acc = BaseAccount(0, "TEST", "0000000000")  # sẽ lỗi nếu bỏ comment
    main()
