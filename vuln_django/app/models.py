from django.db import models


class User(models.Model):
    username = models.CharField(max_length=100, unique=True)
    # [VULN-07] Password stored as plaintext — no hashing
    password = models.CharField(max_length=100)
    email    = models.EmailField()
    is_admin = models.BooleanField(default=False)
    bio      = models.TextField(blank=True, default='')

    def __str__(self):
        return self.username


class Post(models.Model):
    author  = models.ForeignKey(User, on_delete=models.CASCADE)
    title   = models.CharField(max_length=200)
    content = models.TextField()
    created = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
