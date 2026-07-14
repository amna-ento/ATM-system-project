from datetime import datetime
from abc import ABC, abstractmethod
import os


class Account:

    def __init__(self, account_no, name, pin, balance):
        self.__account_no = account_no
        self.__name = name
        self.__pin = pin
        self.__balance = float(balance)
        self.transactions = []

    def get_account_no(self):
        return self.__account_no

    def get_name(self):
        return self.__name

    def check_pin(self, pin):
        return self.__pin == pin

    def get_balance(self):
        return self.__balance

    def deposit(self, amount):
        self.__balance += amount

    def withdraw(self, amount):
        if amount <= self.__balance:
            self.__balance -= amount
            return True
        return False

    def get_data(self):
        return (
            f"{self.__account_no},"
            f"{self.__name},"
            f"{self.__pin},"
            f"{self.__balance}"
        )


class Transaction(ABC):

    def __init__(self, account, amount):
        self.account = account
        self.amount = amount
        self.time = datetime.now()

    @abstractmethod
    def receipt(self):
        pass


class DepositTransaction(Transaction):

    def receipt(self):
        return f"""
        -------- TRANSACTION RECEIPT --------

        Type        : Deposit
        Account No  : {self.account.get_account_no()}
        Name        : {self.account.get_name()}
        Amount      : Rs {self.amount}
        Date        : {self.time}

        New Balance : Rs {self.account.get_balance()}

        -------------------------------------
        """


class WithdrawTransaction(Transaction):

    def receipt(self):
        return f"""
        -------- TRANSACTION RECEIPT --------

        Type        : Withdrawal
        Account No  : {self.account.get_account_no()}
        Name        : {self.account.get_name()}
        Amount      : Rs {self.amount}
        Date        : {self.time}

        New Balance : Rs {self.account.get_balance()}

        -------------------------------------
        """


class FileManager:

    FILE_NAME = "accounts.txt"

    def create_file(self):

        if not os.path.exists(self.FILE_NAME):

            with open(self.FILE_NAME, "w") as file:

                file.write(
                    "1001,Ali,123456,50000\n"
                    "1002,Ahmed,234567,75000\n"
                    "1003,Usman,345678,100000\n"
                    "1004,Sara,456789,30000\n"
                    "1005,Zain,567890,90000\n"
                    "1006,Hassan,678901,45000\n"
                )

    def load_accounts(self):

        self.create_file()

        accounts = []

        with open(self.FILE_NAME, "r") as file:

            for line in file:

                data = line.strip().split(",")

                acc_no = data[0]
                name = data[1]
                pin = data[2]
                balance = data[3]

                account = Account(
                    acc_no,
                    name,
                    pin,
                    balance
                )

                accounts.append(account)

        return accounts

    def save_accounts(self, accounts):

        with open(self.FILE_NAME, "w") as file:

            for account in accounts:

                file.write(
                    account.get_data()
                    + "\n"
                )


class ATM:

    def __init__(self, accounts, file_manager):

        self.accounts = accounts
        self.file_manager = file_manager
        self.current_account = None

    def login(self):

        while True:

            acc_no = input("\nEnter Account Number: ")

            found = None

            for account in self.accounts:

                if account.get_account_no() == acc_no:
                    found = account
                    break

            if found:

                while True:

                    pin = input("Enter 6 digit PIN: ")

                    if len(pin) == 6 and pin.isdigit():

                        if found.check_pin(pin):

                            self.current_account = found

                            print("\nLogin Successful")
                            print("Welcome", found.get_name())

                            return True

                        else:

                            choice = input(
                                "Wrong PIN. Try again? (Y/N): "
                            )

                            if choice.lower() == "n":
                                return False

                    else:

                        print("PIN must be 6 digits")

            else:

                print("Account not found")

    def menu(self):

        while True:

            print("""
============ ATM MENU ============

1. Withdraw
2. Deposit
3. Check Balance
4. Exit

==================================
""")

            choice = input("Enter choice: ")

            if choice == "1":

                self.withdraw()

            elif choice == "2":

                self.deposit()

            elif choice == "3":

                print(
                    "Balance: Rs",
                    self.current_account.get_balance()
                )

            elif choice == "4":

                print("Thank you for using ATM")
                break

            else:

                print("Invalid choice")

    def withdraw(self):

        amount = float(
            input("Enter withdrawal amount: ")
        )

        if self.current_account.withdraw(amount):

            transaction = WithdrawTransaction(
                self.current_account,
                amount
            )

            print(transaction.receipt())

            self.file_manager.save_accounts(
                self.accounts
            )

        else:

            print("Insufficient Balance")

    def deposit(self):

        amount = float(
            input("Enter deposit amount: ")
        )

        self.current_account.deposit(amount)

        transaction = DepositTransaction(
            self.current_account,
            amount
        )

        print(transaction.receipt())

        self.file_manager.save_accounts(
            self.accounts
        )


# main body

file_manager = FileManager()

accounts = file_manager.load_accounts()

atm = ATM(
    accounts,
    file_manager
)

if atm.login():

    atm.menu()

else:

    print("Session Closed")