from django.shortcuts import get_object_or_404, render, redirect
from django.utils.timezone import now
from django.contrib.auth import get_user_model
from .models import Category, Post, Comment
from .forms import ProfileEditForm,PostForm, CommentForm
from django.views.generic import UpdateView,CreateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import Http404
from django.core.paginator import Paginator
from django.urls import reverse
from django.db.models import Count

User = get_user_model()

def filtered_select_posts(posts):
    return posts.select_related(
        'author', 'category', 'location'
    ).annotate(comment_count=Count('comments')).filter(
        is_published=True,
        pub_date__lte=now(),
        category__is_published=True,
    ).order_by('-pub_date')

def index(request):
    post_list = filtered_select_posts(Post.objects)
    paginator = Paginator(post_list,10)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request,'blog/index.html',{'page_obj':page_obj})


def post_detail(request, post_id):
    post = get_object_or_404(Post.objects.select_related('author','category','location'),id=post_id,)
    is_visible = (post.is_published and post.pub_date <= now() and post.category.is_published)
    if request.user != post.author and not is_visible:
       raise Http404
    form = CommentForm()
    comments = post.comments.select_related('author')
    return render(request,'blog/detail.html',{'post':post,'form':form,'comments':comments,})


def category_posts(request, category_slug):
    category = get_object_or_404(
        Category, slug=category_slug, is_published=True
    )
    post_list = filtered_select_posts(category.posts)
    paginator = Paginator(post_list,10)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'blog/category.html', {
        'page_obj': page_obj,
        'category': category
    })

def profile_view(request,username):
    profile = get_object_or_404(User,username=username)
    posts = profile.posts.select_related('author','category','location')

    if request.user != profile:
        posts = filtered_select_posts(posts)
    else:
        posts = posts.annotate(comment_count=Count('comments')).order_by('-pub_date')

    paginator = Paginator(posts,10)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request,'blog/profile.html',{'profile':profile,'page_obj':page_obj,'post_list':page_obj.object_list})

class PostCreateView(LoginRequiredMixin,CreateView):
    model = Post
    form_class = PostForm
    template_name = 'blog/create.html'
    login_url = 'login'

    def form_valid(self,form):
        form.instance.author = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('blog:profile',kwargs={'username':self.request.user.username})

class CommentCreateView(LoginRequiredMixin,CreateView):
    model = Comment
    form_class = CommentForm
    pk_url_kwarg = 'post_id'

    def dispatch(self, request, *args, **kwargs):
        self.post_obj = get_object_or_404(Post,pk=kwargs['post_id'])
        return super().dispatch(request,*args,**kwargs)

    def form_valid(self,form):
        form.instance.author = self.request.user
        form.instance.post = self.post_obj
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('blog:post_detail',kwargs={'post_id':self.post_obj.pk})

class CommentUpdateView(LoginRequiredMixin,UpdateView):
    model = Comment
    form_class = CommentForm
    template_name = 'blog/comment.html'
    pk_url_kwarg = 'comment_id'

    def dispatch(self, request, *args, **kwargs):
        instance = get_object_or_404(Comment,pk=kwargs['comment_id'])
        if instance.author != request.user:
            return redirect('blog:post_detail',post_id=kwargs['post_id'])
        return super().dispatch(request,*args,**kwargs)

    def get_success_url(self):
        return reverse('blog:post_detail',kwargs={'post_id':self.kwargs['post_id']})

class CommentDeleteView(LoginRequiredMixin,DeleteView):
    model = Comment
    template_name = 'blog/comment.html'
    pk_url_kwarg = 'comment_id'

    def dispatch(self, request, *args, **kwargs):
        instance = get_object_or_404(Comment,pk=kwargs['comment_id'])
        if instance.author != request.user:
            return redirect('blog:post_detail',post_id=kwargs['post_id'])
        return super().dispatch(request,*args,**kwargs)

    def get_success_url(self):
        return reverse('blog:post_detail',kwargs={'post_id': self.kwargs['post_id']})

class ProfileEditView(LoginRequiredMixin,UpdateView):
    model = User
    form_class = ProfileEditForm
    template_name = 'blog/profile_edit.html'
    login_url = 'login'

    def get_object(self, queryset=None):
        if self.request.user.username != self.kwargs['username']:
            raise Http404
        return self.request.user

    def get_success_url(self):
        return reverse(
            'blog:profile',
            kwargs={'username': self.object.username}
            )

class PostUpdateView(LoginRequiredMixin, UpdateView):
    model = Post
    form_class = PostForm
    template_name = 'blog/create.html'
    pk_url_kwarg = 'post_id'

    def dispatch(self, request, *args, **kwargs):
        post = get_object_or_404(Post, pk=kwargs['post_id'])
        if post.author != request.user:
            return redirect('blog:post_detail', post_id=post.pk)
        return super().dispatch(request, *args, **kwargs)

    def get_success_url(self):
        return reverse('blog:post_detail', kwargs={'post_id': self.kwargs['post_id']})


class PostDeleteView(LoginRequiredMixin, DeleteView):
    model = Post
    template_name = 'blog/create.html'
    pk_url_kwarg = 'post_id'

    def dispatch(self, request, *args, **kwargs):
        post = get_object_or_404(Post, pk=kwargs['post_id'])
        if post.author != request.user:
            return redirect('blog:post_detail', post_id=post.pk)
        return super().dispatch(request, *args, **kwargs)

    def get_success_url(self):
        return reverse('blog:index')