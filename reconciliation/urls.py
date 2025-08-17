from django.urls import path
from .views.reconcile import ReconcileView

urlpatterns = [
    path("reconcile/", ReconcileView.as_view(), name="reconcile"),
]

