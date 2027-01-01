from django import forms
from django.contrib.auth import get_user_model
from .models import Post,Comment

User = get_user_model()

class ProfileEditForm(forms.ModelForm):
    '''Редактирование данных модели пользователя'''

    class Meta:
        model = User
        fields = ('first_name','last_name','username','email')

class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        exclude = ('author',)
        widgets = {'pub_date':forms.DateTimeInput(format='%Y-%m-%dT%H:%M',attrs={'type':'datetime-local'},),}

    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.fields['pub_date'].input_formats = ('%Y-%m-%dT%H:%M',)

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ('text',)