# seed_db.py
from app import create_app, db
from app.models import User, Post, Comment, Like
from datetime import datetime, timezone, timedelta
import random

app = create_app()

# Using professional image services
POST_IMG = "https://picsum.photos/800/400"

sample_users = [
    {'username': 'john_doe', 'email': 'john@example.com', 'bio': 'Full-stack developer.'},
    {'username': 'jane_smith', 'email': 'jane@example.com', 'bio': 'Digital marketing pro.'},
    {'username': 'alex_tech', 'email': 'alex@example.com', 'bio': 'DevOps and Cloud.'},
    {'username': 'maria_design', 'email': 'maria@example.com', 'bio': 'UI/UX Designer.'}
]

sample_posts = [
    {'title': 'Welcome to BlogHub', 'description': 'Excited to be here!'},
    {'title': 'Flask Tips', 'description': 'How to keep your code clean.'},
    {'title': 'Database Basics', 'description': 'SQLAlchemy makes it so easy.'}
]

sample_comments = ["Awesome!", "Love this content.", "Great read."]

def seed():
    with app.app_context():
        print("--- Resetting Database ---")
        db.drop_all()
        db.create_all()

        print("--- Creating Users ---")
        users = []
        for i, data in enumerate(sample_users):
            gender = 'men' if i % 2 == 0 else 'women'
            
            user_pic = f"https://randomuser.me/api/portraits/{gender}/{i+1}.jpg"
            
            u = User(
                username=data['username'], 
                email=data['email'], 
                bio=data['bio'], 
                profile_picture=user_pic
            )
            db.session.add(u)
            users.append(u)
        db.session.commit()

        print("--- Creating Posts ---")
        posts = []
        for i, data in enumerate(sample_posts):
            author = users[i % len(users)]
            p = Post(
                title=data['title'], 
                description=data['description'], 
                image_url=POST_IMG, 
                user_id=author.id
            )
            db.session.add(p)
            posts.append(p)
        db.session.commit()

        print("--- Creating Comments/Likes ---")
        for p in posts:
            c = Comment(content=random.choice(sample_comments), user_id=random.choice(users).id, post_id=p.id)
            db.session.add(c)
            l = Like(user_id=random.choice(users).id, post_id=p.id)
            db.session.add(l)
        db.session.commit()

        print("--- Database Ready! ---")

if __name__ == '__main__':
    seed()
