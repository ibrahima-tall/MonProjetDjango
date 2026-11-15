from etudiant import views

"""
URL configuration for MonProjetDjango project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from etudiant import views

urlpatterns = [path('api/students/', views.api_students, name='api_students'),
               path('api/external/', views.external_api, name='external_api'),
               path('api/webhook/payment/', views.payment_webhook, name='payment_webhook'),
               path('api/payment/create/', views.create_payment, name='create_payment'),
               path(
    'api/payment/qr/<str:transaction_id>/',
    views.payment_qr,
    name='payment_qr'
),
    path('admin/', admin.site.urls),
    path('' ,views.add_show, name = "addandshow"),
    path('delete/<int:id>/', views.delete_data, name="deletedata"),
    path('<int:id>/', views.update_data, name="updatedata"),
]
