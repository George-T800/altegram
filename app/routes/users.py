from flask import Blueprint, render_template, redirect, url_for, flash, request
from app import db
from app.models import User, Post
from app.forms import UserRegistrationForm, UserEditForm

users_bp = Blueprint('users', __name__)

# THIS IS THE FUNCTION FLASK IS LOOKING FOR
@users_bp.route('/')
def all_users():
    page = request.args.get('page', 1, type=int)
    users = User.query.order_by(User.date_joined.desc()).paginate(
        page=page, per_page=12, error_out=False
    )
    return render_template('users/all_users.html', users=users)

@users_bp.route('/register', methods=['GET', 'POST'])
def register():
    form = UserRegistrationForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data,
            email=form.email.data,
            bio=form.bio.data or '',
            profile_picture=form.profile_picture.data or 'https://placehold.co/150x150.png?text=User'
        )
        db.session.add(user)
        db.session.commit()
        flash(f'User "{user.username}" registered!', 'success')
        return redirect(url_for('users.profile', user_id=user.id))
    return render_template('users/register.html', form=form)

@users_bp.route('/<int:user_id>')
def profile(user_id):
    user = db.get_or_404(User, user_id, description=f'User ID {user_id} not found.')
    page = request.args.get('page', 1, type=int)
    posts = user.posts.order_by(Post.date_posted.desc()).paginate(
        page=page, per_page=6, error_out=False
    )
    return render_template('users/profile.html', user=user, posts=posts)

@users_bp.route('/<int:user_id>/edit', methods=['GET', 'POST'])
def edit_profile(user_id):
    user = db.get_or_404(User, user_id, description=f'User ID {user_id} not found.')
    form = UserEditForm(original_username=user.username, original_email=user.email)

    if form.validate_on_submit():
        user.username = form.username.data
        user.email = form.email.data
        user.bio = form.bio.data or ''
        user.profile_picture = form.profile_picture.data or 'https://placehold.co/150x150.png?text=User'
        db.session.commit()
        flash('Profile updated!', 'success')
        return redirect(url_for('users.profile', user_id=user.id))

    if request.method == 'GET':
        form.username.data = user.username
        form.email.data = user.email
        form.bio.data = user.bio
        form.profile_picture.data = user.profile_picture

    return render_template('users/edit_profile.html', form=form, user=user)

@users_bp.route('/<int:user_id>/delete', methods=['POST'])
def delete_user(user_id):
    user = db.get_or_404(User, user_id, description=f'User ID {user_id} not found.')
    username = user.username
    db.session.delete(user)
    db.session.commit()
    flash(f'User "{username}" deleted.', 'info')
    return redirect(url_for('users.all_users'))