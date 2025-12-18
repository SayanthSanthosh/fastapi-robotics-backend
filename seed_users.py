import sys, os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import SessionLocal, Base, engine
from models import User
import random, string

db = SessionLocal()

print("Seeding started...")

cities = ["Chennai", "Bangalore", "Hyderabad", "Mumbai", "Kochi", "Pune", "Noida"]

for i in range(500):
    try:
        name = "User " + "".join(random.choices(string.ascii_letters, k=5))
        email = f"user{i}@example.com"
        phone = str(random.randint(7000000000, 9999999999))
        age = random.randint(18, 60)
        city = random.choice(cities)

        user = User(
            name=name,
            email=email,
            phone=phone,
            age=age,
            city=city
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        print(f"✅ Created user {i+1}: {user.name} ({user.id})")
    except Exception as e:
        db.rollback()
        print(f"❌ Failed for user {i+1}: {e}")

print("Seeding finished!")
db.close()
