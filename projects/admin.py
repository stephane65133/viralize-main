from django.contrib import admin
from django.db.models import Count
from .models import Idea, Script

# Inline pour les scripts dans Idea
class ScriptInline(admin.TabularInline):
    model = Script
    extra = 0
    readonly_fields = ('tone', 'duration', 'format', 'date', 'created_at')
    fields = ('tone', 'duration', 'format', 'date', 'script_target','created_at')
    show_change_link = True

@admin.register(Idea)
class IdeaAdmin(admin.ModelAdmin):
    list_display = (
        'user', 'title', 'short_text',
        'scripts_count',
        'created_at', 'updated_at'
    )
    list_filter = ('user', 'created_at')
    date_hierarchy = 'created_at'
    search_fields = ('title', 'text', 'user__username')
    autocomplete_fields = ('user',)
    inlines = (ScriptInline,)
    list_select_related = ('user',)
    list_per_page = 25

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.annotate(_scripts_count=Count('scripts', distinct=True))

    def short_text(self, obj):
        return obj.text[:50] + ('…' if len(obj.text) > 50 else '')
    short_text.short_description = "Texte"

    def scripts_count(self, obj):
        return obj._scripts_count
    scripts_count.short_description = "Nb scripts"
    scripts_count.admin_order_field = '_scripts_count'


@admin.register(Script)
class ScriptAdmin(admin.ModelAdmin):
    list_display = (
        'idea', 'date', 'tone', 'format',
        'get_duration_display',
        'created_at', 'updated_at'
    )
    list_filter = ('tone', 'format', 'date', 'created_at')
    date_hierarchy = 'date'
    search_fields = ('content', 'idea__text', 'idea__user__username')
    autocomplete_fields = ('idea',)
    list_select_related = ('idea', 'idea__user')
    list_per_page = 25
    readonly_fields = ('created_at', 'updated_at')
