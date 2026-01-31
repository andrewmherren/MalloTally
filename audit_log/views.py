from auditlog.models import LogEntry
from django.contrib.auth.decorators import login_required, permission_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, render

from .models import UserLoginLog


@login_required
@permission_required("audit_log.can_view_audit_log", raise_exception=True)
def audit_log_list(request):
    """List all audit log entries with filtering"""
    from django.utils.dateparse import parse_date

    # Get filter parameters
    search_query = request.GET.get("q", "")
    model_filter = request.GET.get("model", "")
    user_filter = request.GET.get("user", "")
    date_from = request.GET.get("date_from", "")
    date_to = request.GET.get("date_to", "")

    # Query LogEntry (django-auditlog)
    log_entries = LogEntry.objects.select_related("actor", "content_type").order_by(
        "-timestamp"
    )

    # Apply filters
    if search_query:
        log_entries = log_entries.filter(
            Q(object_repr__icontains=search_query)
            | Q(actor__username__icontains=search_query)
        )

    if model_filter:
        log_entries = log_entries.filter(content_type__model=model_filter)

    if user_filter:
        log_entries = log_entries.filter(actor__username=user_filter)

    if date_from:
        parsed_date_from = parse_date(date_from)
        if parsed_date_from:
            log_entries = log_entries.filter(timestamp__date__gte=parsed_date_from)

    if date_to:
        parsed_date_to = parse_date(date_to)
        if parsed_date_to:
            log_entries = log_entries.filter(timestamp__date__lte=parsed_date_to)

    # Get unique models and users for filter dropdowns
    models = (
        LogEntry.objects.values_list("content_type__model", flat=True)
        .distinct()
        .order_by("content_type__model")
    )
    users = (
        LogEntry.objects.values_list("actor__username", flat=True)
        .exclude(actor__isnull=True)
        .distinct()
        .order_by("actor__username")
    )

    # Limit to recent 100 entries for performance
    log_entries = log_entries[:100]

    context = {
        "log_entries": log_entries,
        "search_query": search_query,
        "model_filter": model_filter,
        "user_filter": user_filter,
        "date_from": date_from,
        "date_to": date_to,
        "models": models,
        "users": users,
    }

    return render(request, "audit_log/log_list.html", context)


@login_required
@permission_required("audit_log.can_view_audit_log", raise_exception=True)
def audit_log_detail(request, pk):
    """Show detailed view of a specific audit log entry"""
    log_entry = get_object_or_404(LogEntry, pk=pk)

    # Parse changes to show field-by-field
    changes = []
    if log_entry.changes:
        for field, values in log_entry.changes.items():
            if isinstance(values, list) and len(values) == 2:
                changes.append(
                    {"field": field, "old_value": values[0], "new_value": values[1]}
                )
            else:
                changes.append({"field": field, "old_value": "", "new_value": values})

    context = {"log_entry": log_entry, "changes": changes}

    return render(request, "audit_log/log_detail.html", context)


@login_required
def my_login_history(request):
    """Show current user's own login/logout history"""
    login_logs = UserLoginLog.objects.filter(user=request.user).order_by("-timestamp")[
        :50
    ]

    context = {"login_logs": login_logs}

    return render(request, "audit_log/my_login_history.html", context)


@login_required
@permission_required("audit_log.can_view_audit_log", raise_exception=True)
def all_login_history(request):
    """Show all users' login/logout history (admin only)"""
    search_query = request.GET.get("q", "")

    login_logs = UserLoginLog.objects.select_related("user").order_by("-timestamp")

    if search_query:
        login_logs = login_logs.filter(user__username__icontains=search_query)

    login_logs = login_logs[:100]

    context = {"login_logs": login_logs, "search_query": search_query}

    return render(request, "audit_log/all_login_history.html", context)
