from flask import Blueprint, render_template, request, redirect, url_for
from app.models import User, Post

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def home():
    page = request.args.get('page', 1, type=int)

    posts = Post.query.order_by(Post.date_posted.desc()).paginate(
        page=page,
        per_page=6,
        error_out=False
    )

    recent_users = User.query.order_by(User.date_joined.desc()).limit(5).all()

    total_posts = Post.query.count()
    total_users = User.query.count()

    return render_template(
        'home.html',
        posts=posts,
        recent_users=recent_users,
        total_posts=total_posts,
        total_users=total_users,
        post_count=total_posts,
        user_count=total_users
    )


@main_bp.route('/index')
def index():
    return redirect(url_for('main.home'))


@main_bp.route('/about')
def about():
    user_count = User.query.count()
    post_count = Post.query.count()

    return render_template(
        'about.html',
        user_count=user_count,
        post_count=post_count
    )