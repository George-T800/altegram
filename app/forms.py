# app/forms.py
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField, SelectField
from wtforms.validators import DataRequired, Email, Length, URL, Optional, ValidationError
from app.models import User

class UserRegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=80)], render_kw={'placeholder': 'Enter username'})
    email = StringField('Email', validators=[DataRequired(), Email(), Length(max=120)], render_kw={'placeholder': 'Enter email address'})
    bio = TextAreaField('Bio', validators=[Optional(), Length(max=500)], render_kw={'placeholder': 'Tell us about yourself...', 'rows': 4})
    profile_picture = StringField('Profile Picture URL', validators=[Optional(), URL(), Length(max=500)], render_kw={'placeholder': 'https://example.com/photo.jpg'})
    submit = SubmitField('Register')

    def __init__(self, original_username=None, original_email=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.original_username = original_username
        self.original_email = original_email

    def validate_username(self, field):
        if field.data != self.original_username:
            user = User.query.filter_by(username=field.data).first()
            if user:
                raise ValidationError('Username already taken.')

    def validate_email(self, field):
        if field.data != self.original_email:
            user = User.query.filter_by(email=field.data).first()
            if user:
                raise ValidationError('Email already registered.')

class UserEditForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=80)])
    email = StringField('Email', validators=[DataRequired(), Email(), Length(max=120)])
    bio = TextAreaField('Bio', validators=[Optional(), Length(max=500)], render_kw={'rows': 4})
    profile_picture = StringField('Profile Picture URL', validators=[Optional(), URL(), Length(max=500)])
    submit = SubmitField('Update Profile')

    def __init__(self, original_username, original_email, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.original_username = original_username
        self.original_email = original_email

    def validate_username(self, field):
        if field.data != self.original_username:
            user = User.query.filter_by(username=field.data).first()
            if user:
                raise ValidationError('Username already taken.')

    def validate_email(self, field):
        if field.data != self.original_email:
            user = User.query.filter_by(email=field.data).first()
            if user:
                raise ValidationError('Email already registered.')

class PostForm(FlaskForm):
    title = StringField('Post Title', validators=[DataRequired(), Length(min=3, max=200)], render_kw={'placeholder': 'Enter post title'})
    description = TextAreaField('Description', validators=[DataRequired(), Length(min=10)], render_kw={'placeholder': 'Write your post content...', 'rows': 8})
    image_url = StringField('Image URL', validators=[Optional(), URL(), Length(max=500)], render_kw={'placeholder': 'https://example.com/image.jpg'})
    user_id = SelectField('Author', coerce=int, validators=[DataRequired()])
    submit = SubmitField('Publish Post')

class PostEditForm(FlaskForm):
    title = StringField('Post Title', validators=[DataRequired(), Length(min=3, max=200)])
    description = TextAreaField('Description', validators=[DataRequired(), Length(min=10)], render_kw={'rows': 8})
    image_url = StringField('Image URL', validators=[Optional(), URL(), Length(max=500)])
    submit = SubmitField('Update Post')

class CommentForm(FlaskForm):
    content = TextAreaField('Comment', validators=[DataRequired(), Length(min=1, max=1000)], render_kw={'placeholder': 'Write a comment...', 'rows': 3})
    user_id = SelectField('Comment as', coerce=int, validators=[DataRequired()])
    submit = SubmitField('Post Comment')

class SearchForm(FlaskForm):
    query = StringField('Search', validators=[DataRequired(), Length(min=1, max=200)], render_kw={'placeholder': 'Search posts...'})
    submit = SubmitField('Search')