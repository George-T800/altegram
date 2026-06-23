from datetime import datetime, timezone
from app import db


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    bio = db.Column(db.Text, default='')

    profile_picture = db.Column(
        db.String(500),
        default='https://placehold.co/150x150.png?text=User'
    )

    date_joined = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc)
    )

    posts = db.relationship(
        'Post',
        backref='author',
        lazy='dynamic',
        cascade='all, delete-orphan'
    )

    comments = db.relationship(
        'Comment',
        backref='commenter',
        lazy='dynamic',
        cascade='all, delete-orphan'
    )

    likes = db.relationship(
        'Like',
        backref='liker',
        lazy='dynamic',
        cascade='all, delete-orphan'
    )

    def post_count(self):
        return self.posts.count()

    def has_liked_post(self, post):
        return Like.query.filter_by(
            user_id=self.id,
            post_id=post.id
        ).first() is not None

    def __repr__(self):
        return f'<User {self.username}>'


class Post(db.Model):
    __tablename__ = 'posts'

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)

    image_url = db.Column(
        db.String(500),
        default='https://placehold.co/800x400.png?text=Blog+Post'
    )

    date_posted = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        index=True
    )

    date_updated = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('users.id'),
        nullable=False
    )

    comments = db.relationship(
        'Comment',
        backref='post',
        lazy='dynamic',
        cascade='all, delete-orphan'
    )

    likes = db.relationship(
        'Like',
        backref='post',
        lazy='dynamic',
        cascade='all, delete-orphan'
    )

    def like_count(self):
        return self.likes.count()

    def comment_count(self):
        return self.comments.count()

    def __repr__(self):
        return f'<Post {self.title}>'


class Comment(db.Model):
    __tablename__ = 'comments'

    id = db.Column(db.Integer, primary_key=True)

    content = db.Column(db.Text, nullable=False)

    date_posted = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc)
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('users.id'),
        nullable=False
    )

    post_id = db.Column(
        db.Integer,
        db.ForeignKey('posts.id'),
        nullable=False
    )

    def __repr__(self):
        return f'<Comment {self.id}>'


class Like(db.Model):
    __tablename__ = 'likes'

    id = db.Column(db.Integer, primary_key=True)

    date_liked = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc)
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('users.id'),
        nullable=False
    )

    post_id = db.Column(
        db.Integer,
        db.ForeignKey('posts.id'),
        nullable=False
    )

    __table_args__ = (
        db.UniqueConstraint('user_id', 'post_id', name='unique_user_post_like'),
    )

    def __repr__(self):
        return f'<Like User={self.user_id} Post={self.post_id}>'