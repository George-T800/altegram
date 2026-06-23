from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from app import db
from app.models import Post, User, Comment, Like
from app.forms import PostForm, PostEditForm, CommentForm, SearchForm

posts_bp = Blueprint('posts', __name__)

@posts_bp.route('/')
def all_posts():
    page = request.args.get('page', 1, type=int)
    per_page = current_app.config.get('POSTS_PER_PAGE', 6)
    posts = Post.query.order_by(Post.date_posted.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    return render_template('posts/all_posts.html', posts=posts)

@posts_bp.route('/create', methods=['GET', 'POST'])
def create():
    form = PostForm()
    users = User.query.order_by(User.username).all()
    form.user_id.choices = [(u.id, u.username) for u in users]

    if not form.user_id.choices:
        flash('You need to register a user before creating a post.', 'warning')
        return redirect(url_for('users.register'))

    if form.validate_on_submit():
        post = Post(
            title=form.title.data,
            description=form.description.data,
            image_url=form.image_url.data or 'https://placehold.co/800x400.png?text=Blog+Post',
            user_id=form.user_id.data
        )
        db.session.add(post)
        db.session.commit()
        flash(f'Post "{post.title}" has been published!', 'success')
        return redirect(url_for('posts.view', post_id=post.id))

    return render_template('posts/create.html', form=form)

@posts_bp.route('/<int:post_id>')
def view(post_id):
    post = db.get_or_404(Post, post_id, description=f'Post ID {post_id} not found.')
    comment_form = CommentForm()
    users = User.query.order_by(User.username).all()
    comment_form.user_id.choices = [(u.id, u.username) for u in users]
    comments = post.comments.order_by(Comment.date_posted.desc()).all()
    all_users = User.query.order_by(User.username).all()

    return render_template('posts/view.html', post=post, comment_form=comment_form, comments=comments, all_users=all_users)

@posts_bp.route('/<int:post_id>/edit', methods=['GET', 'POST'])
def edit(post_id):
    post = db.get_or_404(Post, post_id, description=f'Post ID {post_id} not found.')
    form = PostEditForm()

    if form.validate_on_submit():
        post.title = form.title.data
        post.description = form.description.data
        post.image_url = form.image_url.data or 'https://placehold.co/800x400.png?text=Blog+Post'
        db.session.commit()
        flash(f'Post "{post.title}" has been updated!', 'success')
        return redirect(url_for('posts.view', post_id=post.id))

    if request.method == 'GET':
        form.title.data = post.title
        form.description.data = post.description
        form.image_url.data = post.image_url

    return render_template('posts/edit.html', form=form, post=post)

@posts_bp.route('/<int:post_id>/delete', methods=['POST'])
def delete(post_id):
    post = db.get_or_404(Post, post_id, description=f'Post ID {post_id} not found.')
    title = post.title
    db.session.delete(post)
    db.session.commit()
    flash(f'Post "{title}" has been deleted.', 'info')
    return redirect(url_for('posts.all_posts'))

@posts_bp.route('/<int:post_id>/comment', methods=['POST'])
def add_comment(post_id):
    post = db.get_or_404(Post, post_id, description=f'Post ID {post_id} not found.')
    form = CommentForm()
    form.user_id.choices = [(u.id, u.username) for u in User.query.order_by(User.username).all()]

    if form.validate_on_submit():
        comment = Comment(
            content=form.content.data,
            user_id=form.user_id.data,
            post_id=post.id
        )
        db.session.add(comment)
        db.session.commit()
        flash('Comment added!', 'success')

    return redirect(url_for('posts.view', post_id=post.id))

@posts_bp.route('/comment/<int:comment_id>/delete', methods=['POST'])
def delete_comment(comment_id):
    comment = db.get_or_404(Comment, comment_id, description=f'Comment ID {comment_id} not found.')
    post_id = comment.post_id
    db.session.delete(comment)
    db.session.commit()
    flash('Comment deleted.', 'info')
    return redirect(url_for('posts.view', post_id=post_id))

@posts_bp.route('/<int:post_id>/like/<int:user_id>', methods=['POST'])
def toggle_like(post_id, user_id):
    post = db.get_or_404(Post, post_id, description=f'Post ID {post_id} not found.')
    user = db.get_or_404(User, user_id, description=f'User ID {user_id} not found.')
    existing_like = Like.query.filter_by(user_id=user.id, post_id=post.id).first()

    if existing_like:
        db.session.delete(existing_like)
        db.session.commit()
        flash('Like removed.', 'info')
    else:
        like = Like(user_id=user.id, post_id=post.id)
        db.session.add(like)
        db.session.commit()
        flash('Post liked!', 'success')

    return redirect(url_for('posts.view', post_id=post.id))

@posts_bp.route('/search', methods=['GET', 'POST'])
def search():
    query_str = request.args.get('query', '')
    if request.method == 'POST':
        query_str = request.form.get('query', '')
        return redirect(url_for('posts.search', query=query_str))

    posts = None
    if query_str:
        page = request.args.get('page', 1, type=int)
        posts = Post.query.filter(
            db.or_(Post.title.ilike(f'%{query_str}%'), Post.description.ilike(f'%{query_str}%'))
        ).order_by(Post.date_posted.desc()).paginate(page=page, per_page=6, error_out=False)

    return render_template('posts/search_results.html', posts=posts, query=query_str)