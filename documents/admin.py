"""Django admin configuration for the documents application."""

from django.contrib import admin

from .models import Category, Document, Tag


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'created_at')
    search_fields = ('name', 'description')
    ordering = ('name',)
    readonly_fields = ('created_at',)


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)
    ordering = ('name',)


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'author',
        'category',
        'is_published',
        'views',
        'created_at',
        'updated_at',
    )
    list_filter = ('is_published', 'category', 'created_at')
    list_select_related = ('author', 'category')
    search_fields = ('title', 'body', 'slug', 'author__username', 'category__name', 'tags__name')
    ordering = ('-created_at',)
    prepopulated_fields = {'slug': ('title',)}
    filter_horizontal = ('tags',)
    date_hierarchy = 'created_at'
    readonly_fields = ('created_at', 'updated_at')
