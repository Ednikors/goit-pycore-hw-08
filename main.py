from collections import UserDict
from datetime import datetime, timedelta
from decorators import input_error
import pickle

SAVE_FILE = "addressbook.pkl"


class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)

class Name(Field):
    def __init__(self, value):
        if not value:
            raise ValueError("Name cannot be empty")
        self.value = value

class Phone(Field):
    def __init__(self, value):
        if not self.__validate_number(value):
            raise ValueError("Phone number must be 10 digits and contain only numbers")
        self.value = value

    def set_phone_number(self, new_number):
        if not self.__validate_number(new_number):
            raise ValueError("Phone number must be 10 digits and contain only numbers")
        self.value = new_number

    def __validate_number(self, number):
        return number.isdigit() and len(number) == 10

class Birthday(Field):
    def __init__(self, value):
        try:
            self.value = datetime.strptime(value, "%d.%m.%Y")
        except ValueError:
            raise ValueError("Invalid date format. Use DD.MM.YYYY")

    def __str__(self):
        return self.value.strftime("%d.%m.%Y")

class Record:
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    def __str__(self):
        phones_str = '; '.join(p.value for p in self.phones)
        birthday_str = f", birthday: {self.birthday}" if self.birthday else ""
        return f"Contact name: {self.name.value}, phones: {phones_str}{birthday_str}"
    
    def add_phone(self, phone):
        self.phones.append(Phone(phone))

    def edit_phone(self, old_phone_number, new_phone_number):
        phone = self.find_phone(old_phone_number)
        if phone:
            phone.set_phone_number(new_phone_number)
        else:
            raise ValueError(f"Phone {old_phone_number} not found")
        
    def remove_phone(self, phone_number):
        phone = self.find_phone(phone_number)
        if phone:
            self.phones.remove(phone)
        else:
            raise ValueError(f"Phone {phone_number} not found")
        
    def find_phone(self, phone):
        for phone_number in self.phones:
            if phone_number.value == phone:
                return phone_number
        return None
    
    def add_birthday(self, birthday):
        """Add birthday to the contact"""
        self.birthday = Birthday(birthday)

class AddressBook(UserDict):
    def add_record(self, record):
        self.data[record.name.value] = record

    def delete(self, name):
        if name in self.data:
            self.data.pop(name)
        else:
            raise KeyError(f"Contact {name} not found")
        
    def find(self, name):
        return self.data.get(name)
    
    def get_upcoming_birthdays(self):
        """Returns a list of contacts who have birthdays in the next 7 days"""
        today = datetime.now()
        upcoming = []
        
        for record in self.data.values():
            if record.birthday:
                birthday_this_year = record.birthday.value.replace(year=today.year)
                
                if birthday_this_year < today:
                    birthday_this_year = birthday_this_year.replace(year=today.year + 1)
                days_until = (birthday_this_year - today).days
                
                if 0 <= days_until <= 7:
                    congratulation_date = birthday_this_year
                    if congratulation_date.weekday() == 5: 
                        congratulation_date += timedelta(days=2)
                    elif congratulation_date.weekday() == 6:
                        congratulation_date += timedelta(days=1)
                    
                    upcoming.append({
                        "name": record.name.value,
                        "congratulation_date": congratulation_date.strftime("%d.%m.%Y")
                    })
        
        return upcoming

def save_data(book, filename=SAVE_FILE):
    with open(filename, "wb") as f:
        pickle.dump(book, f)


def load_data(filename=SAVE_FILE):
    try:
        with open(filename, "rb") as f:
            return pickle.load(f)
    except FileNotFoundError:
        return AddressBook()

def parse_input(user_input):
    cmd, *args = user_input.split()
    cmd = cmd.strip().lower()
    return cmd, *args

@input_error
def add_contact(args, book: AddressBook):
    name, phone, *_ = args
    record = book.find(name)
    message = "Contact updated."
    if record is None:
        record = Record(name)
        book.add_record(record)
        message = "Contact added."
    if phone:
        record.add_phone(phone)
    return message

@input_error
def change_contact(args, book: AddressBook):
    name, old_phone, new_phone = args
    record = book.find(name)
    if record:
        record.edit_phone(old_phone, new_phone)
        return f"Phone changed for {name}."
    else:
        raise KeyError(f"Contact {name} not found")

@input_error
def show_phone(args, book: AddressBook):
    name = args[0]
    record = book.find(name)
    if record:
        if record.phones:
            phones = '; '.join(p.value for p in record.phones)
            return f"{name}: {phones}"
        else:
            return f"{name} has no phone numbers."
    else:
        raise KeyError(f"Contact {name} not found")

@input_error
def show_all(args, book: AddressBook):
    if not book.data:
        return "Address book is empty."
    
    result = []
    for name, record in book.data.items():
        result.append(str(record))
    return '\n'.join(result)

@input_error
def add_birthday(args, book: AddressBook):
    name, birthday = args
    record = book.find(name)
    if record:
        record.add_birthday(birthday)
        return f"Birthday added for {name}."
    else:
        raise KeyError(f"Contact {name} not found")

@input_error
def show_birthday(args, book: AddressBook):
    name = args[0]
    record = book.find(name)
    if record:
        if record.birthday:
            return f"{name}'s birthday: {record.birthday}"
        else:
            return f"{name} has no birthday set."
    else:
        raise KeyError(f"Contact {name} not found")

@input_error
def birthdays(args, book: AddressBook):
    upcoming = book.get_upcoming_birthdays()
    if not upcoming:
        return "No birthdays in the next 7 days."
    
    result = ["Upcoming birthdays:"]
    for item in upcoming:
        result.append(f"- {item['name']}: {item['congratulation_date']}")
    return '\n'.join(result)

def main():
    book = load_data()

    print("Welcome to the assistant bot!")
    
    while True:
        user_input = input("Enter a command: ")
        command, *args = parse_input(user_input)

        if command in ["close", "exit"]:
            save_data(book)
            print("Data saved. Good bye!")
            break

        elif command == "hello":
            print("How can I help you?")

        elif command == "add":
            print(add_contact(args, book))

        elif command == "change":
            print(change_contact(args, book))

        elif command == "phone":
            print(show_phone(args, book))

        elif command == "all":
            print(show_all(args, book))

        elif command == "add-birthday":
            print(add_birthday(args, book))

        elif command == "show-birthday":
            print(show_birthday(args, book))

        elif command == "birthdays":
            print(birthdays(args, book))

        else:
            print("Invalid command.")

if __name__ == "__main__":
    main()