from .models import Agency


def agencies(request):
    """Provide a list of agencies for templates."""
    try:
        ag = Agency.objects.all()
    except Exception:
        ag = []
    return {'agencies': ag}
