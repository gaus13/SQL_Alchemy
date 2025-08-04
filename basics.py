#imports
from sqlalchemy import create_engine, text ,Column, String, ForeignKey, Integer
 #base class for any model
from sqlalchemy.orm import sessionmaker, declarative_base , relationship
from sqlalchemy.exc import IntegrityError


# create your DB
engine = create_engine('sqlite:///mydatabase.db', echo=False)
Base= declarative_base() 
#sessionmaker binds session to engine
Session = sessionmaker(bind=engine)
session = Session()

# Define Models(User/Task)
class User(Base):
    __tablename__ = "users"
    id= Column(Integer, primary_key=True)
    name = Column(String, nullable=False)  #nullable false means we cannot keep it empty
    email = Column(String, nullable= False, unique=True)
    tasks =  relationship('Task', back_populates='user' , cascade="all, delete-orphan")


class Task(Base):
        __tablename__ = "tasks"
        id = Column(Integer, primary_key=True)
        title = Column(String(50), nullable=True)
        description = Column(String)
        user_id = Column(Integer, ForeignKey('users.id'))   #foreign-key: fetches the id of user as links 
        user = relationship('User', back_populates='tasks')



Base.metadata.create_all(engine)

# utility function
def get_user_by_email(email):
      return session.query(User).filter_by(email=email).first()

def confirm_action(prompt:str) -> bool:
      return input(f"{prompt} (yes/no):").strip().lower() == 'yes'

# crud operation
def add_user():
    name = input("Enter user name: ").strip()
    email = input("Enter the email: ").strip()
    if get_user_by_email(email):
        print(f"user already exists: {email}")
        return  # <--- This return is necessary!
    try:
        session.add(User(name=name, email=email))
        session.commit()
        print(f'User: {name} added!')
    except IntegrityError:
        session.rollback()
        print(f'ERROR')


def add_task():
      email = input("Enter the email of user to add tasks: ").strip()
      user = get_user_by_email(email)
      if not user:
            print(f'NO user found with that mail')
            return

      title= input("Enter the title: ").strip()
      description  = input("Enter the description: ").strip()
      session.add(Task(title=title, description = description, user=user))
      session.commit()   
      print(f"Added to the database: {title}:{description}")

# Query user
def query_user():
     for user in session.query(User).all():  #session.query pure db mein jata hai aur search karta hai user
        print(f"ID: {user.id}, Name: {user.name}, Email: {user.email}")          

def query_task():
     email = input("Enter the email of the user for tasks: ").strip()
     user = get_user_by_email(email)
     if not user:
          print("There was no user with that mail")
          return
     
     if not user.tasks:
          print(f"User {user.name} has no tasks")
          return

     for task in user.tasks:
          print(f"Task ID: {task.id}, Title: {task.title}" ) 


def update_user():
     email = input("Email of who you want to update")
     user = get_user_by_email(email)
     if not user:
          print("There is no such user: ")
          return
     
     user.name = input("Enter a new name for the user (leave blank to stay the same): ") or user.name  #or wala part is just to keep it same if no change made
     user.email = input("Enter a new email (leave blank to stay the same): ") or user.email
     session.commit()
     print("User has been Updated! ")


# Deleting (it could be either user or task)
def delete_user():
     email = input("Email of the person who you want to delete ")
     user = get_user_by_email(email)
     if not user:
       print("There is no such user")
       return
     
     if confirm_action("Are you sure you want to delete: {user.name}?"):
          session.delete(user)
          session.commit()
          print("User has been deleted!")

def delete_task():
     email = input("Enter the email linked to the tasks: ")
     user = get_user_by_email(email)

     for task in user.tasks:
          print(f"TASK ID: {task.id}, Title: {task.title}")

     task_id = input("Enter the ID of the task to delete: ")
     task = next((t for t in user.tasks if str(t.id)== task_id), None)
     
     if confirm_action(f"Are you sure you want to delete the task: {task_id}? "):
          session.delete(task)
          session.commit()
          print("Task has been deleted")


# Main Operation

def main() -> None:
  actions = {
        '1':add_user,
        '2':add_task,
        '3':query_user,
        '4':query_task,
        '5': update_user,
        '6': delete_user,
        '7': delete_task
  }

  while True:
      print("\nOptions:\n1. Add User\n2. Add Task\n3. Query Users\n4. Query Tasks\n5. Update User\n6. Delete User\n7. Delete Task\n8. Exit")
      choice = input("Enter an option: ")
      if choice == "8":
            print("Adios")
            break
      action = actions.get(choice)
      if action:
            action()
      else:
            print("That is not an option!")

if __name__ == "__main__":
    main()