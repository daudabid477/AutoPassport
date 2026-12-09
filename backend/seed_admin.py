import getpass
import sys

from app.database import Base, SessionLocal, engine
from app.models import User
from app.security import encrypt, hash_password



def is_valid_phone(phone: str):
    
    if phone.startswith("+"):
        phone = phone[1:]

    if not phone.isdigit():
        return False

    if len(phone) < 10 or len(phone) > 15:
        return False

    return True

def main():
    Base.metadata.create_all(bind=engine)
    
    full_name = input("Admin full name [Workshop Admin]: ").strip()
    if full_name == "":
        full_name = "Workshop Admin"
        
    email = input("Admin email [admin@autopassport.com]: ").strip().lower()
    if email == "":
        email = "admin@autopassport.com"
        
    phone = input("Admin phone [+923001234567]: ").strip()
    if phone == "":
        phone = "+923001234567"
        
    if "@" not in email or "." not in email:
        print("Error: Please enter a valid email address.")
        return
    
    if not is_valid_phone(phone):
        print("Error: Phone must be 10-15 digits (optional leading +).")
        return
    
    password = getpass.getpass("Admin password (8-72 chars): ")
    if len(password) < 8 or len(password) > 72:
        print("Error: Password must be between 8 and 72 characters.")
        return
    
    confirm = getpass.getpass("Confirm password: ")
    if password != confirm:
        print("Error: Passwords do not match.")
        return
    
    db = SessionLocal()
    try:
        existing = db.query(User).filter(User.email == email).first()
        if existing is not None:
            print(f"User '{email}' already exists (role={existing.role}).")
            return 
        
        admin = User(full_name=full_name, email=email, password_hash=hash_password(password), phone_encrypted=encrypt(phone), role="admin",)
        
        db.add(admin)
        db.commit()
        print(f"Created admin user: {admin.email}")
    finally:
        db.close()
        
if __name__ == "__main__":
    main()
        
